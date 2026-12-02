"""
Triage module for Health AI.

This module provides functionality for assessing patient symptoms
using simplified Schmitt-Thompson triage protocols.
"""

class TriageAssessment:
    """
    Class for conducting a triage assessment using a specific protocol.
    """
    
    def __init__(self, protocol):
        """
        Initialize the triage assessment with a protocol.
        
        Args:
            protocol: Protocol object containing triage questions and logic
        """
        self.protocol = protocol
        self.patient_responses = {}
        self.current_disposition = None
        self.assessment_complete = False
        
        # Organize questions by acuity level
        self.questions_by_acuity = {}
        if "triage_questions" in protocol:
            self.questions_by_acuity = protocol["triage_questions"]
        
        # Track which questions have been asked
        self.asked_questions = set()
        
        # Acuity levels in order of severity (highest to lowest)
        self.acuity_levels = ["call_911_now", "go_to_ed_now", "see_today_in_office", "home_care"]
    
    def get_initial_assessment_questions(self):
        """
        Get the initial assessment questions for the protocol.
        
        Returns:
            List of initial assessment question objects
        """
        if "initial_assessment_questions" in self.protocol:
            return self.protocol["initial_assessment_questions"]
        return []
    
    def get_next_question(self):
        """
        Get the next triage question to ask based on acuity level.
        
        Returns:
            Question object with id, text, and acuity_level, or None if no more questions
        """
        # If assessment is already complete, no more questions
        if self.assessment_complete:
            return None
        
        # Check each acuity level in order of severity
        for acuity_level in self.acuity_levels:
            if acuity_level in self.questions_by_acuity:
                questions = self.questions_by_acuity[acuity_level]
                
                # Find the first question that hasn't been asked yet
                for i, question in enumerate(questions):
                    question_id = question.get("id", f"{acuity_level}_{i}")
                    if question_id not in self.asked_questions:
                        # Add acuity level to the question
                        question_with_acuity = question.copy()
                        if "id" not in question_with_acuity:
                            question_with_acuity["id"] = question_id
                        question_with_acuity["acuity_level"] = acuity_level
                        return question_with_acuity
        
        # If we've asked all questions, the assessment is complete
        self.assessment_complete = True
        
        # If no disposition has been set, default to the lowest acuity
        if self.current_disposition is None and self.acuity_levels:
            self.current_disposition = self.acuity_levels[-1]
        
        return None
    
    def process_response(self, question_id, response):
        """
        Process a patient response to a triage question.
        
        Args:
            question_id: ID of the question being answered
            response: Patient's response text
            
        Returns:
            Boolean indicating whether the response was positive for the criteria
        """
        # Mark the question as asked
        self.asked_questions.add(question_id)
        
        # Store the response
        self.patient_responses[question_id] = response
        
        # Find the question and its acuity level
        acuity_level = None
        question = None
        
        for level in self.acuity_levels:
            if level in self.questions_by_acuity:
                for q in self.questions_by_acuity[level]:
                    q_id = q.get("id", "")
                    if q_id == question_id:
                        question = q
                        acuity_level = level
                        break
            if question:
                break
        
        if not question:
            return False
        
        # Check if the response meets the positive criteria
        positive_criteria = question.get("positive_criteria", "yes").lower()
        is_positive = positive_criteria in response.lower()
        
        # If positive, set the disposition to this acuity level
        if is_positive:
            self.current_disposition = acuity_level
            
            # If this is the highest acuity level, we can end the assessment
            if acuity_level == self.acuity_levels[0]:
                self.assessment_complete = True
        
        return is_positive
    
    def get_final_disposition(self):
        """
        Get the final disposition based on the assessment.
        
        Returns:
            Dictionary with level and description of the disposition
        """
        if not self.current_disposition:
            # Default to lowest acuity if no disposition set
            if self.acuity_levels:
                self.current_disposition = self.acuity_levels[-1]
            else:
                return {"level": "unknown", "description": "Unable to determine"}
        
        # Map acuity levels to human-readable descriptions
        descriptions = {
            "call_911_now": "Emergency - Call 911 Now",
            "go_to_ed_now": "Emergency - Go to Emergency Department Now",
            "see_today_in_office": "Urgent - See Doctor Today",
            "home_care": "Non-urgent - Home Care"
        }
        
        description = descriptions.get(
            self.current_disposition, 
            f"Disposition: {self.current_disposition}"
        )
        
        return {
            "level": self.current_disposition,
            "description": description
        }
    
    def extract_symptoms(self):
        """
        Extract symptoms from patient responses.
        
        Returns:
            Dictionary of symptoms with descriptions
        """
        symptoms = {}
        
        # Extract symptoms from positive responses to triage questions
        for acuity_level in self.acuity_levels:
            if acuity_level in self.questions_by_acuity:
                for question in self.questions_by_acuity[acuity_level]:
                    question_id = question.get("id", "")
                    if question_id in self.patient_responses:
                        response = self.patient_responses[question_id]
                        positive_criteria = question.get("positive_criteria", "yes").lower()
                        
                        if positive_criteria in response.lower():
                            symptom_description = question.get("symptom_description", "")
                            if symptom_description:
                                symptoms[question_id] = {
                                    "description": symptom_description,
                                    "acuity_level": acuity_level
                                }
        
        # Extract information from initial assessment questions
        if "initial_assessment_questions" in self.protocol:
            for question in self.protocol["initial_assessment_questions"]:
                question_id = question.get("id", "")
                if question_id in self.patient_responses:
                    response = self.patient_responses[question_id]
                    
                    # Try to extract specific information based on question type
                    if "when" in question["text"].lower() or "start" in question["text"].lower():
                        symptoms["onset"] = {
                            "description": "Onset",
                            "value": response
                        }
                    elif "scale" in question["text"].lower() or "rate" in question["text"].lower():
                        symptoms["severity"] = {
                            "description": "Pain Severity",
                            "value": response
                        }
                    elif "where" in question["text"].lower() or "located" in question["text"].lower():
                        symptoms["location"] = {
                            "description": "Location",
                            "value": response
                        }
                    elif "constant" in question["text"].lower() or "come and go" in question["text"].lower():
                        symptoms["pattern"] = {
                            "description": "Pain Pattern",
                            "value": response
                        }
        
        return symptoms
    
    def calculate_diagnosis_probabilities(self):
        """
        Calculate probabilities for potential diagnoses based on symptoms.
        
        Returns:
            List of diagnosis objects with name and confidence percentage
        """
        if "potential_diagnoses" not in self.protocol:
            return []
        
        # Extract symptoms from patient responses
        symptoms = self.extract_symptoms()
        symptom_descriptions = [s.get("description", "").lower() for s in symptoms.values()]
        
        # Calculate confidence for each potential diagnosis
        diagnoses = []
        for diagnosis in self.protocol["potential_diagnoses"]:
            confidence = diagnosis.get("base_confidence", 50)
            
            # Check for required symptoms
            required_symptoms = diagnosis.get("required_symptoms", [])
            has_all_required = True
            for req_symptom in required_symptoms:
                if not any(req_symptom.lower() in desc for desc in symptom_descriptions):
                    has_all_required = False
                    break
            
            if not has_all_required:
                continue  # Skip this diagnosis if missing required symptoms
            
            # Add points for supporting symptoms
            supporting_symptoms = diagnosis.get("supporting_symptoms", [])
            symptom_weight = diagnosis.get("symptom_weight", 10)
            for sup_symptom in supporting_symptoms:
                if any(sup_symptom.lower() in desc for desc in symptom_descriptions):
                    confidence += symptom_weight
            
            # Subtract points for contradicting symptoms
            contradicting_symptoms = diagnosis.get("contradicting_symptoms", [])
            contradiction_weight = diagnosis.get("contradiction_weight", 20)
            for con_symptom in contradicting_symptoms:
                if any(con_symptom.lower() in desc for desc in symptom_descriptions):
                    confidence -= contradiction_weight
            
            # Check if acuity level matches expected
            expected_acuity = diagnosis.get("expected_acuity", "")
            if expected_acuity and self.current_disposition == expected_acuity:
                confidence += 15
            
            # Ensure confidence is within bounds
            confidence = max(0, min(confidence, 100))
            
            diagnoses.append({
                "name": diagnosis["name"],
                "confidence": confidence
            })
        
        # Sort by confidence (highest first)
        diagnoses.sort(key=lambda x: x["confidence"], reverse=True)
        
        return diagnoses
