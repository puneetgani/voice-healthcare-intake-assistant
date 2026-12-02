# Triage Clinical Logic Implementation

This document outlines the implementation approach for the clinical triage logic that will power the Health AI voice-assisted healthcare intake assistant, based on Schmitt-Thompson protocols.

## 1. System Architecture Overview

The triage clinical logic will be implemented as a Python-based decision engine that:
- Processes patient responses from the voice interaction
- Applies Schmitt-Thompson-style decision trees
- Determines appropriate disposition (urgency level)
- Generates structured clinical assessment data
- Outputs recommendations based on symptom severity

## 2. Core Components

### Protocol Selection Module
```python
class ProtocolSelector:
    """
    Selects the appropriate symptom protocol based on chief complaint
    and SMAP (See More Appropriate Protocol) questions.
    """
    
    def __init__(self, protocols_database):
        self.protocols_database = protocols_database
        self.keyword_index = self._build_keyword_index()
    
    def _build_keyword_index(self):
        """Build searchable index of keywords to protocols"""
        keyword_index = {}
        for protocol_id, protocol in self.protocols_database.items():
            for keyword in protocol['search_words']:
                if keyword in keyword_index:
                    keyword_index[keyword].append(protocol_id)
                else:
                    keyword_index[keyword] = [protocol_id]
        return keyword_index
    
    def find_matching_protocols(self, chief_complaint):
        """Find protocols that match the chief complaint keywords"""
        matches = []
        words = chief_complaint.lower().split()
        for word in words:
            if word in self.keyword_index:
                matches.extend(self.keyword_index[word])
        
        # Return unique matches sorted by relevance (frequency)
        return sorted(set(matches), 
                     key=lambda x: matches.count(x), 
                     reverse=True)
    
    def ask_smap_questions(self, potential_protocols):
        """
        Generate SMAP questions to determine the most appropriate protocol
        when multiple protocols match the chief complaint.
        """
        smap_questions = []
        for protocol_id in potential_protocols:
            protocol = self.protocols_database[protocol_id]
            if 'smap_questions' in protocol:
                for question in protocol['smap_questions']:
                    smap_questions.append({
                        'protocol_id': protocol_id,
                        'question': question['text'],
                        'redirect_condition': question['condition'],
                        'redirect_to': question['redirect_to']
                    })
        
        return smap_questions
    
    def select_protocol(self, chief_complaint, smap_responses=None):
        """
        Select the most appropriate protocol based on chief complaint
        and optional SMAP question responses.
        """
        potential_protocols = self.find_matching_protocols(chief_complaint)
        
        if not potential_protocols:
            return None
        
        if len(potential_protocols) == 1 or not smap_responses:
            return potential_protocols[0]
        
        # Process SMAP responses to find the most appropriate protocol
        for protocol_id in potential_protocols:
            protocol = self.protocols_database[protocol_id]
            if 'smap_questions' in protocol:
                for question in protocol['smap_questions']:
                    question_id = question['id']
                    if question_id in smap_responses:
                        if self._evaluate_smap_condition(
                            question['condition'], 
                            smap_responses[question_id]
                        ):
                            return question['redirect_to']
        
        # Default to the most relevant protocol if no SMAP redirects
        return potential_protocols[0]
    
    def _evaluate_smap_condition(self, condition, response):
        """Evaluate if a SMAP response meets the redirect condition"""
        if condition == 'yes' and response.lower() in ['yes', 'y', 'true']:
            return True
        if condition == 'no' and response.lower() in ['no', 'n', 'false']:
            return False
        # Add more complex condition evaluations as needed
        return False
```

### Triage Assessment Module
```python
class TriageAssessment:
    """
    Implements the core triage logic based on Schmitt-Thompson protocols.
    Asks questions in order of acuity and determines appropriate disposition.
    """
    
    # Disposition (urgency) levels from highest to lowest
    DISPOSITION_LEVELS = [
        "call_911_now",
        "go_to_ed_now",
        "go_to_ed_or_pcp_now",
        "go_to_office_now",
        "see_today_in_office",
        "see_today_or_tomorrow",
        "see_within_3_days",
        "see_within_2_weeks",
        "home_care"
    ]
    
    def __init__(self, protocol):
        self.protocol = protocol
        self.patient_responses = {}
        self.current_disposition = None
        self.assessment_complete = False
        self.current_question_index = 0
        self.questions_by_acuity = self._organize_questions_by_acuity()
    
    def _organize_questions_by_acuity(self):
        """Organize triage questions by acuity level"""
        questions_by_acuity = {}
        for level in self.DISPOSITION_LEVELS:
            if level in self.protocol['triage_questions']:
                questions_by_acuity[level] = self.protocol['triage_questions'][level]
        return questions_by_acuity
    
    def get_next_question(self):
        """
        Get the next triage question to ask based on current acuity level.
        Returns None when assessment is complete.
        """
        if self.assessment_complete:
            return None
        
        # Start with highest acuity questions and work down
        for level in self.DISPOSITION_LEVELS:
            if level not in self.questions_by_acuity:
                continue
                
            questions = self.questions_by_acuity[level]
            for i, question in enumerate(questions):
                question_id = f"{level}_{i}"
                if question_id not in self.patient_responses:
                    return {
                        'id': question_id,
                        'text': question['text'],
                        'acuity_level': level
                    }
        
        # If we've asked all questions, assessment is complete
        self.assessment_complete = True
        return None
    
    def process_response(self, question_id, response):
        """
        Process a patient response to a triage question and update disposition
        if criteria are met.
        """
        self.patient_responses[question_id] = response
        
        # Extract acuity level and question index from question_id
        acuity_level, question_index = question_id.split('_')
        question_index = int(question_index)
        
        # Get the question details
        question = self.questions_by_acuity[acuity_level][question_index]
        
        # Check if response meets criteria for this disposition level
        if self._evaluate_response_criteria(question, response):
            # If criteria met, set disposition to this acuity level
            self.current_disposition = acuity_level
            
            # If we've determined a high acuity disposition, we can stop assessment
            if self.DISPOSITION_LEVELS.index(acuity_level) <= 2:  # High acuity (0-2)
                self.assessment_complete = True
    
    def _evaluate_response_criteria(self, question, response):
        """
        Evaluate if a response meets the criteria for a positive finding
        that would trigger the associated disposition level.
        """
        criteria = question.get('positive_criteria', 'yes')
        
        if criteria == 'yes':
            return response.lower() in ['yes', 'y', 'true']
        elif criteria == 'no':
            return response.lower() in ['no', 'n', 'false']
        elif criteria == 'value_gt':
            threshold = question.get('threshold', 0)
            try:
                return float(response) > threshold
            except ValueError:
                return False
        elif criteria == 'value_lt':
            threshold = question.get('threshold', 0)
            try:
                return float(response) < threshold
            except ValueError:
                return False
        
        # Add more criteria evaluation as needed
        return False
    
    def get_initial_assessment_questions(self):
        """Get the initial assessment questions for this protocol"""
        if 'initial_assessment_questions' in self.protocol:
            return self.protocol['initial_assessment_questions']
        return []
    
    def get_care_advice(self):
        """Get care advice based on final disposition"""
        if not self.current_disposition:
            return []
            
        if 'care_advice' in self.protocol and self.current_disposition in self.protocol['care_advice']:
            return self.protocol['care_advice'][self.current_disposition]
        return []
    
    def get_final_disposition(self):
        """
        Get the final disposition after assessment is complete.
        Default to lowest acuity if no criteria were met.
        """
        if not self.assessment_complete:
            return None
            
        if self.current_disposition:
            return {
                'level': self.current_disposition,
                'description': self._get_disposition_description(self.current_disposition)
            }
        
        # Default to home care if no criteria were met
        return {
            'level': 'home_care',
            'description': self._get_disposition_description('home_care')
        }
    
    def _get_disposition_description(self, level):
        """Get human-readable description of disposition level"""
        descriptions = {
            "call_911_now": "Emergency: Call 911 immediately",
            "go_to_ed_now": "Emergency: Go to the Emergency Department now",
            "go_to_ed_or_pcp_now": "Urgent: Go to the Emergency Department or see your doctor now",
            "go_to_office_now": "Urgent: See your doctor now",
            "see_today_in_office": "See your doctor today",
            "see_today_or_tomorrow": "See your doctor today or tomorrow",
            "see_within_3_days": "See your doctor within 3 days",
            "see_within_2_weeks": "See your doctor within 2 weeks",
            "home_care": "Home care appropriate"
        }
        return descriptions.get(level, level)
```

### Report Generation Module
```python
class ReportGenerator:
    """
    Generates structured clinical reports based on triage assessment results.
    """
    
    def __init__(self, protocol, assessment):
        self.protocol = protocol
        self.assessment = assessment
        self.patient_info = {}
    
    def set_patient_info(self, info):
        """Set basic patient information for the report"""
        self.patient_info = info
    
    def generate_report(self):
        """
        Generate a structured clinical report based on the assessment results.
        """
        if not self.assessment.assessment_complete:
            return {"error": "Assessment not complete"}
        
        disposition = self.assessment.get_final_disposition()
        
        report = {
            "timestamp": self._get_timestamp(),
            "patient_id": self.patient_info.get("patient_id", "Unknown"),
            "visit_type": self.patient_info.get("visit_type", "Initial Consultation"),
            "chief_complaint": self.protocol.get("title", "Unknown"),
            "urgency_level": disposition["level"],
            "urgency_description": disposition["description"],
            "key_symptoms": self._extract_key_symptoms(),
            "diagnosis_probabilities": self._generate_diagnosis_probabilities(),
            "ai_recommendation": self._generate_recommendations(),
            "care_advice": self.assessment.get_care_advice()
        }
        
        # Add status tag based on urgency
        if self.assessment.DISPOSITION_LEVELS.index(disposition["level"]) <= 4:
            report["status"] = "Symptoms Worsening"
        else:
            report["status"] = "Stable"
        
        report["ready_for_review"] = True
        
        return report
    
    def _get_timestamp(self):
        """Get current timestamp in ISO format"""
        from datetime import datetime
        return datetime.now().isoformat()
    
    def _extract_key_symptoms(self):
        """Extract key symptoms from patient responses"""
        key_symptoms = []
        
        # Extract primary symptom from protocol title
        primary_symptom = {
            "type": "primary",
            "description": self.protocol.get("title", "Unknown")
        }
        
        # Add location if available
        location_response = self._find_response_by_keyword("location")
        if location_response:
            primary_symptom["location"] = location_response
        
        # Add duration if available
        duration_response = self._find_response_by_keyword("duration", "start", "began", "how long")
        if duration_response:
            primary_symptom["duration"] = duration_response
        
        # Add severity if available
        severity_response = self._find_response_by_keyword("severity", "pain level", "scale", "rate")
        if severity_response:
            primary_symptom["severity"] = severity_response
        
        key_symptoms.append(primary_symptom)
        
        # Add associated symptoms based on positive responses to triage questions
        for question_id, response in self.assessment.patient_responses.items():
            acuity_level, question_index = question_id.split('_')
            question_index = int(question_index)
            
            question = self.assessment.questions_by_acuity[acuity_level][question_index]
            if self.assessment._evaluate_response_criteria(question, response):
                # This is a positive finding, add as associated symptom
                key_symptoms.append({
                    "type": "associated",
                    "description": question["symptom_description"] if "symptom_description" in question else question["text"]
                })
        
        return key_symptoms
    
    def _find_response_by_keyword(self, *keywords):
        """Find a patient response that contains any of the given keywords"""
        for question_id, response in self.assessment.patient_responses.items():
            acuity_level, question_index = question_id.split('_')
            question_index = int(question_index)
            
            question = self.assessment.questions_by_acuity[acuity_level][question_index]
            question_text = question["text"].lower()
            
            for keyword in keywords:
                if keyword.lower() in question_text:
                    return response
        
        # Also check initial assessment questions
        for iaq in self.assessment.get_initial_assessment_questions():
            if "id" in iaq and iaq["id"] in self.assessment.patient_responses:
                question_text = iaq["text"].lower()
                for keyword in keywords:
                    if keyword.lower() in question_text:
                        return self.assessment.patient_responses[iaq["id"]]
        
        return None
    
    def _generate_diagnosis_probabilities(self):
        """
        Generate potential diagnoses with confidence percentages
        based on symptom pattern matching.
        """
        # In a real implementation, this would use a 
(Content truncated due to size limit. Use line ranges to read in chunks)