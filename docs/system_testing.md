# Health AI System Testing and Validation

This document outlines the testing and validation approach for the Health AI voice-assisted healthcare intake assistant. The testing strategy ensures that all components work together seamlessly and that the system meets the functional requirements specified in the project.

## 1. Test Strategy Overview

The testing approach follows a multi-layered strategy:

1. **Unit Testing**: Testing individual components in isolation
2. **Integration Testing**: Testing interactions between components
3. **System Testing**: Testing the complete system end-to-end
4. **Scenario Testing**: Testing with realistic patient scenarios
5. **Validation**: Ensuring the system meets the specified requirements

## 2. Unit Testing

### 2.1 Triage Protocol Testing

```python
# test_protocols.py

import unittest
from health_ai.protocols import load_protocol_database
from health_ai.triage import ProtocolSelector

class TestProtocols(unittest.TestCase):
    
    def setUp(self):
        self.protocol_database = load_protocol_database()
        self.protocol_selector = ProtocolSelector(self.protocol_database)
    
    def test_protocol_loading(self):
        """Test that protocols load correctly"""
        self.assertIsNotNone(self.protocol_database)
        self.assertIn("abdominal_pain", self.protocol_database)
        self.assertIn("headache", self.protocol_database)
        self.assertIn("fever", self.protocol_database)
    
    def test_protocol_selection(self):
        """Test that protocols are selected correctly based on chief complaint"""
        # Test exact match
        matches = self.protocol_selector.find_matching_protocols("abdominal pain")
        self.assertIn("abdominal_pain", matches)
        
        # Test partial match
        matches = self.protocol_selector.find_matching_protocols("I have a bad headache")
        self.assertIn("headache", matches)
        
        # Test synonym match
        matches = self.protocol_selector.find_matching_protocols("My stomach hurts")
        self.assertIn("abdominal_pain", matches)
        
        # Test no match
        matches = self.protocol_selector.find_matching_protocols("I feel great today")
        self.assertEqual(len(matches), 0)
    
    def test_protocol_structure(self):
        """Test that protocols have the required structure"""
        for protocol_id, protocol in self.protocol_database.items():
            self.assertIn("id", protocol)
            self.assertIn("title", protocol)
            self.assertIn("search_words", protocol)
            self.assertIsInstance(protocol["search_words"], list)
            
            if "initial_assessment_questions" in protocol:
                self.assertIsInstance(protocol["initial_assessment_questions"], list)
                for question in protocol["initial_assessment_questions"]:
                    self.assertIn("id", question)
                    self.assertIn("text", question)
            
            if "triage_questions" in protocol:
                self.assertIsInstance(protocol["triage_questions"], dict)
                for acuity_level, questions in protocol["triage_questions"].items():
                    self.assertIsInstance(questions, list)
                    for question in questions:
                        self.assertIn("text", question)
                        self.assertIn("positive_criteria", question)

if __name__ == "__main__":
    unittest.main()
```

### 2.2 Triage Assessment Testing

```python
# test_triage.py

import unittest
from health_ai.protocols import load_protocol_database
from health_ai.triage import TriageAssessment

class TestTriageAssessment(unittest.TestCase):
    
    def setUp(self):
        self.protocol_database = load_protocol_database()
        self.abdominal_protocol = self.protocol_database["abdominal_pain"]
        self.triage_assessment = TriageAssessment(self.abdominal_protocol)
    
    def test_initial_assessment_questions(self):
        """Test that initial assessment questions are retrieved correctly"""
        questions = self.triage_assessment.get_initial_assessment_questions()
        self.assertIsNotNone(questions)
        self.assertGreater(len(questions), 0)
        self.assertIn("text", questions[0])
    
    def test_triage_questions(self):
        """Test that triage questions are organized by acuity level"""
        # Check that questions are organized by acuity
        self.assertIn("call_911_now", self.triage_assessment.questions_by_acuity)
        self.assertIn("go_to_ed_now", self.triage_assessment.questions_by_acuity)
        
        # Check that we can get the next question
        next_question = self.triage_assessment.get_next_question()
        self.assertIsNotNone(next_question)
        self.assertIn("id", next_question)
        self.assertIn("text", next_question)
        self.assertIn("acuity_level", next_question)
    
    def test_response_processing(self):
        """Test that responses are processed correctly"""
        # Get first question (should be highest acuity)
        question = self.triage_assessment.get_next_question()
        
        # Process a negative response
        self.triage_assessment.process_response(question["id"], "no")
        
        # Check that disposition is not set for negative response
        self.assertIsNone(self.triage_assessment.current_disposition)
        
        # Get next question
        question = self.triage_assessment.get_next_question()
        
        # Process a positive response
        self.triage_assessment.process_response(question["id"], "yes")
        
        # Check that disposition is set for positive response
        self.assertIsNotNone(self.triage_assessment.current_disposition)
    
    def test_complete_assessment(self):
        """Test a complete assessment flow"""
        # Process all questions with "no" responses
        while not self.triage_assessment.assessment_complete:
            question = self.triage_assessment.get_next_question()
            if question:
                self.triage_assessment.process_response(question["id"], "no")
        
        # Check that assessment is complete
        self.assertTrue(self.triage_assessment.assessment_complete)
        
        # Check that we have a final disposition
        disposition = self.triage_assessment.get_final_disposition()
        self.assertIsNotNone(disposition)
        self.assertIn("level", disposition)
        self.assertIn("description", disposition)

if __name__ == "__main__":
    unittest.main()
```

### 2.3 Report Generation Testing

```python
# test_report.py

import unittest
import json
from datetime import datetime
from health_ai.protocols import load_protocol_database
from health_ai.triage import TriageAssessment
from health_ai.report import AIReportGenerator

class TestReportGeneration(unittest.TestCase):
    
    def setUp(self):
        self.protocol_database = load_protocol_database()
        self.abdominal_protocol = self.protocol_database["abdominal_pain"]
        self.triage_assessment = TriageAssessment(self.abdominal_protocol)
        
        # Simulate patient responses
        self.triage_assessment.patient_responses = {
            "iaq_1": "It started yesterday afternoon around 3 PM",
            "iaq_2": "7 out of 10",
            "iaq_3": "It's been constant and getting worse",
            "iaq_4": "Lower right abdomen",
            "call_911_now_0": "no",  # Difficulty breathing
            "call_911_now_1": "no",  # Loss of consciousness
            "go_to_ed_now_0": "no",  # Severe pain
            "go_to_ed_now_1": "no",  # Blood in stool
            "see_today_in_office_0": "yes",  # Nausea or vomiting
            "see_today_in_office_1": "no"    # Moderate fever
        }
        
        # Set the disposition based on responses
        self.triage_assessment.current_disposition = "see_today_in_office"
        self.triage_assessment.assessment_complete = True
        
        # Create patient info
        self.patient_info = {
            "patient_id": "TEST-001",
            "visit_type": "Initial Consultation",
            "name": "Test Patient",
            "age": 35,
            "gender": "Female"
        }
        
        # Create report generator
        self.report_generator = AIReportGenerator(self.triage_assessment, self.patient_info)
    
    def test_report_generation(self):
        """Test that a report is generated correctly"""
        report_data = self.report_generator.generate_report()
        
        # Check report structure
        self.assertIn("header", report_data)
        self.assertIn("patient_info", report_data)
        self.assertIn("clinical_info", report_data)
        self.assertIn("metadata", report_data)
        
        # Check header
        self.assertIn("title", report_data["header"])
        self.assertIn("timestamp", report_data["header"])
        self.assertIn("status_tag", report_data["header"])
        
        # Check patient info
        self.assertEqual(report_data["patient_info"]["patient_id"], "TEST-001")
        self.assertEqual(report_data["patient_info"]["visit_type"], "Initial Consultation")
        
        # Check clinical info
        self.assertIn("key_symptoms", report_data["clinical_info"])
        self.assertIn("diagnosis_probabilities", report_data["clinical_info"])
        self.assertIn("ai_recommendation", report_data["clinical_info"])
        
        # Check key symptoms
        self.assertIn("primary", report_data["clinical_info"]["key_symptoms"])
        self.assertEqual(report_data["clinical_info"]["key_symptoms"]["primary"]["description"], "Abdominal Pain")
        self.assertEqual(report_data["clinical_info"]["key_symptoms"]["primary"]["location"], "Lower right abdomen")
    
    def test_report_formatting(self):
        """Test that the report is formatted correctly as text"""
        report_text = self.report_generator.format_report_text()
        
        # Check that the text contains key elements
        self.assertIn("Patient Report", report_text)
        self.assertIn("Clinical Assessment Summary", report_text)
        self.assertIn("Patient ID: TEST-001", report_text)
        self.assertIn("Abdominal Pain", report_text)
        self.assertIn("Lower right abdomen", report_text)
        self.assertIn("Diagnosis Probabilities", report_text)
        self.assertIn("AI Recommendation", report_text)
    
    def test_report_export(self):
        """Test that the report can be exported as JSON"""
        # Export to a temporary file
        import tempfile
        with tempfile.NamedTemporaryFile(suffix=".json") as temp:
            success = self.report_generator.export_report_json(temp.name)
            self.assertTrue(success)
            
            # Read the file and check content
            with open(temp.name, 'r') as f:
                report_data = json.load(f)
                self.assertIn("header", report_data)
                self.assertIn("patient_info", report_data)
                self.assertIn("clinical_info", report_data)

if __name__ == "__main__":
    unittest.main()
```

## 3. Integration Testing

### 3.1 Triage and Report Integration

```python
# test_triage_report_integration.py

import unittest
from health_ai.protocols import load_protocol_database
from health_ai.triage import ProtocolSelector, TriageAssessment
from health_ai.report import AIReportGenerator

class TestTriageReportIntegration(unittest.TestCase):
    
    def setUp(self):
        self.protocol_database = load_protocol_database()
        self.protocol_selector = ProtocolSelector(self.protocol_database)
    
    def test_end_to_end_flow(self):
        """Test the end-to-end flow from protocol selection to report generation"""
        # 1. Select protocol based on chief complaint
        chief_complaint = "I have stomach pain in my lower right abdomen"
        matches = self.protocol_selector.find_matching_protocols(chief_complaint)
        self.assertGreater(len(matches), 0)
        protocol_id = matches[0]
        protocol = self.protocol_database[protocol_id]
        
        # 2. Create triage assessment
        assessment = TriageAssessment(protocol)
        
        # 3. Process responses
        # Get initial assessment questions
        iaq_questions = assessment.get_initial_assessment_questions()
        for i, question in enumerate(iaq_questions):
            # Simulate responses to initial assessment questions
            if "when" in question["text"].lower() or "start" in question["text"].lower():
                assessment.patient_responses[question["id"]] = "Yesterday afternoon"
            elif "scale" in question["text"].lower() or "rate" in question["text"].lower():
                assessment.patient_responses[question["id"]] = "7 out of 10"
            elif "constant" in question["text"].lower() or "come and go" in question["text"].lower():
                assessment.patient_responses[question["id"]] = "It's constant and getting worse"
            elif "where" in question["text"].lower() or "located" in question["text"].lower():
                assessment.patient_responses[question["id"]] = "Lower right abdomen"
            else:
                assessment.patient_responses[question["id"]] = "Yes"
        
        # Process triage questions
        while not assessment.assessment_complete:
            question = assessment.get_next_question()
            if question:
                # Simulate a positive response to a medium acuity question
                if "nausea" in question["text"].lower() or "vomiting" in question["text"].lower():
                    assessment.process_response(question["id"], "yes")
                else:
                    assessment.process_response(question["id"], "no")
        
        # 4. Generate report
        patient_info = {"patient_id": "INT-TEST-001", "visit_type": "Integration Test"}
        report_generator = AIReportGenerator(assessment, patient_info)
        report = report_generator.generate_report()
        
        # 5. Verify report
        self.assertIsNotNone(report)
        self.assertIn("header", report)
        self.assertIn("clinical_info", report)
        
        # Verify that the report contains the expected information
        self.assertEqual(report["clinical_info"]["key_symptoms"]["primary"]["description"], "Abdominal Pain")
        self.assertEqual(report["clinical_info"]["key_symptoms"]["primary"]["location"], "Lower right abdomen")
        
        # Verify that the disposition matches our expected outcome
        self.assertEqual(assessment.current_disposition, "see_today_in_office")

if __name__ == "__main__":
    unittest.main()
```

### 3.2 Voice Agent Integration Testing

```python
# test_voice_agent_integration.py

import unittest
import asyncio
import numpy as np
from unittest.mock import MagicMock, patch

from health_ai.protocols import load_protocol_database
from health_ai.voice_agent import create_health_ai_agent, setup_voice_pipeline

class TestVoiceAgentIntegration(unittest.TestCase):
    
    def setUp(self):
        self.protocol_database = load_protocol_database()
        self.patient_info = {
            "patient_id": "VOICE-TEST-001",
            "visit_type": "Voice Integration Test"
        }
    
    @patch('agents.voice.AudioInput')
    @patch('agents.voice.VoicePipeline')
    async def test_voice_pipeline_setup(self, mock_pipeline, mock_audio_input):
        """Test that the voice pipeline is set up correctly"""
        # Set up mocks
        mock_pipeline.return_value.run.return_value.stream = MagicMock(return_value=asyncio.sleep(0))
        
        # Create the pipeline
        pipeline = await setup_voice_pipeline(self.protocol_database, self.patient_info)
        
        # Verify pipeline was created
        self.assertIsNotNone(pipeline)
        
        # Create simulated audio input
        buffer = np.zeros((24000 * 3,), dtype=np.int16)  # 3 seconds of silence
    
(Content truncated due to size limit. Use line ranges to read in chunks)