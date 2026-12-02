"""
Report module for Health AI.

This module provides functionality for generating structured medical reports
based on triage assessments.
"""

import json
from datetime import datetime

class AIReportGenerator:
    """
    Class for generating AI-powered medical reports based on triage assessments.
    """
    
    def __init__(self, triage_assessment, patient_info=None):
        """
        Initialize the report generator with a triage assessment.
        
        Args:
            triage_assessment: TriageAssessment object with completed assessment
            patient_info: Optional dictionary of patient information
        """
        self.triage_assessment = triage_assessment
        self.patient_info = patient_info or {}
        self.report_data = None
    
    def generate_report(self):
        """
        Generate a structured report based on the triage assessment.
        
        Returns:
            Dictionary containing the structured report data
        """
        if not self.triage_assessment.assessment_complete:
            raise ValueError("Cannot generate report for incomplete assessment")
        
        # Get disposition
        disposition = self.triage_assessment.get_final_disposition()
        
        # Map disposition to status tag
        status_tag_map = {
            "call_911_now": "Symptoms Worsening",
            "go_to_ed_now": "Symptoms Worsening",
            "see_today_in_office": "Ready for Review",
            "home_care": "Stable"
        }
        status_tag = status_tag_map.get(disposition["level"], "Ready for Review")
        
        # Create report structure
        self.report_data = {
            "header": {
                "title": "Patient Report",
                "subtitle": "Clinical Assessment Summary",
                "timestamp": datetime.now().strftime("%B %d, %Y %H:%M"),
                "status_tag": status_tag
            },
            "patient_info": {
                "patient_id": self.patient_info.get("patient_id", "Unknown"),
                "visit_type": self.patient_info.get("visit_type", "Consultation"),
                "urgency_level": f"{self._map_urgency_level(disposition['level'])} - {status_tag}"
            },
            "clinical_info": {
                "key_symptoms": self._extract_key_symptoms(),
                "diagnosis_probabilities": self._generate_diagnosis_probabilities(),
                "ai_recommendation": self._generate_recommendation(disposition)
            },
            "metadata": {
                "generated_by": "Health AI",
                "version": "0.1.0",
                "last_updated": datetime.now().isoformat()
            }
        }
        
        return self.report_data
    
    def _map_urgency_level(self, disposition_level):
        """
        Map disposition level to urgency level.
        
        Args:
            disposition_level: Disposition level from triage assessment
            
        Returns:
            String representing urgency level
        """
        urgency_map = {
            "call_911_now": "Emergency",
            "go_to_ed_now": "High",
            "see_today_in_office": "Medium",
            "home_care": "Low"
        }
        return urgency_map.get(disposition_level, "Medium")
    
    def _extract_key_symptoms(self):
        """
        Extract key symptoms from the triage assessment.
        
        Returns:
            Dictionary containing primary and associated symptoms
        """
        # Get all symptoms from the assessment
        symptoms = self.triage_assessment.extract_symptoms()
        
        # Determine the primary symptom (from protocol title)
        primary_symptom = {
            "description": self.triage_assessment.protocol["title"],
            "location": "unspecified",
            "duration": "unspecified"
        }
        
        # Try to extract location and duration from symptoms
        if "location" in symptoms:
            primary_symptom["location"] = symptoms["location"]["value"]
        
        if "onset" in symptoms:
            primary_symptom["duration"] = symptoms["onset"]["value"]
        
        # Extract associated symptoms
        associated_symptoms = []
        for symptom_id, symptom in symptoms.items():
            if symptom_id not in ["location", "onset", "severity", "pattern"]:
                if "description" in symptom:
                    associated_symptoms.append(symptom["description"])
        
        return {
            "primary": primary_symptom,
            "associated": associated_symptoms
        }
    
    def _generate_diagnosis_probabilities(self):
        """
        Generate diagnosis probabilities based on the triage assessment.
        
        Returns:
            List of diagnosis objects with name and confidence percentage
        """
        return self.triage_assessment.calculate_diagnosis_probabilities()
    
    def _generate_recommendation(self, disposition):
        """
        Generate a recommendation based on the disposition.
        
        Args:
            disposition: Disposition object from triage assessment
            
        Returns:
            Dictionary containing recommendation details
        """
        # Map disposition level to recommendation
        recommendation_map = {
            "call_911_now": {
                "action": "Call 911 immediately",
                "urgency": "Emergency",
                "details": "This appears to be a medical emergency requiring immediate attention. Please call 911 or go to the nearest emergency department immediately."
            },
            "go_to_ed_now": {
                "action": "Go to the emergency department now",
                "urgency": "High priority",
                "details": "Based on the assessment, this condition requires prompt evaluation in an emergency department. Please proceed to the nearest emergency department."
            },
            "see_today_in_office": {
                "action": "Schedule same-day appointment",
                "urgency": "Medium priority",
                "details": "This condition should be evaluated by a healthcare provider today. Please contact your primary care provider for a same-day appointment."
            },
            "home_care": {
                "action": "Home care with follow-up as needed",
                "urgency": "Low priority",
                "details": "Based on the assessment, this condition can be managed at home. Follow the home care instructions provided and contact your healthcare provider if symptoms worsen or persist."
            }
        }
        
        # Get recommendation based on disposition level
        recommendation = recommendation_map.get(
            disposition["level"],
            {
                "action": "Consult with healthcare provider",
                "urgency": "Medium priority",
                "details": "Please consult with your healthcare provider regarding these symptoms."
            }
        )
        
        # Customize recommendation based on diagnoses
        diagnoses = self.triage_assessment.calculate_diagnosis_probabilities()
        if diagnoses:
            top_diagnosis = diagnoses[0]["name"]
            if "details" in recommendation:
                recommendation["details"] += f" The most likely diagnosis is {top_diagnosis}."
        
        return recommendation
    
    def format_report_text(self):
        """
        Format the report as a text string.
        
        Returns:
            Formatted report text
        """
        if not self.report_data:
            self.generate_report()
        
        report = []
        
        # Header
        report.append(self.report_data["header"]["title"])
        report.append(self.report_data["header"]["subtitle"])
        report.append(f"Generated by Health AI • {self.report_data['header']['timestamp']}")
        report.append("")
        
        # Status tag
        report.append(f"{self.report_data['header']['status_tag']}  ")
        report.append("Ready for Review  ")
        
        # Patient info
        report.append(f"Patient ID: {self.report_data['patient_info']['patient_id']}")
        report.append("")
        report.append(f"Visit Type: {self.report_data['patient_info']['visit_type']}  ")
        report.append(f"Urgency Level: {self.report_data['patient_info']['urgency_level']}  ")
        report.append("")
        
        # Key symptoms
        report.append("Key Symptoms:  ")
        primary = self.report_data["clinical_info"]["key_symptoms"]["primary"]
        report.append(f"Primary: {primary['description']}  ")
        report.append(f"Location: {primary['location']}  ")
        report.append(f"Duration: {primary['duration']}  ")
        report.append("")
        
        # Associated symptoms
        if self.report_data["clinical_info"]["key_symptoms"]["associated"]:
            report.append("Associated Symptoms:  ")
            for symptom in self.report_data["clinical_info"]["key_symptoms"]["associated"]:
                report.append(f"- {symptom}  ")
            report.append("")
        
        # Diagnosis probabilities
        report.append("Diagnosis Probabilities:  ")
        for diagnosis in self.report_data["clinical_info"]["diagnosis_probabilities"]:
            report.append(f"- {diagnosis['name']}: {diagnosis['confidence']}%  ")
        report.append("")
        
        # AI recommendation
        recommendation = self.report_data["clinical_info"]["ai_recommendation"]
        report.append("AI Recommendation:  ")
        report.append(f"- Action: {recommendation['action']}  ")
        report.append(f"- Urgency: {recommendation['urgency']}  ")
        report.append("")
        report.append(f"{recommendation['details']}")
        report.append("")
        
        # Options
        report.append("Options:  ")
        report.append("[Export Report] [Share with Team]  ")
        report.append(f"Last updated: {self.report_data['header']['timestamp']}")
        
        return "\n".join(report)
    
    def export_report_json(self, filename):
        """
        Export the report as a JSON file.
        
        Args:
            filename: Path to save the JSON file
            
        Returns:
            Boolean indicating success
        """
        if not self.report_data:
            self.generate_report()
        
        try:
            with open(filename, 'w') as f:
                json.dump(self.report_data, f, indent=2)
            return True
        except Exception as e:
            print(f"Error exporting report: {e}")
            return False
    
    def export_report_text(self, filename):
        """
        Export the report as a text file.
        
        Args:
            filename: Path to save the text file
            
        Returns:
            Boolean indicating success
        """
        try:
            with open(filename, 'w') as f:
                f.write(self.format_report_text())
            return True
        except Exception as e:
            print(f"Error exporting report: {e}")
            return False
