"""
Protocols module for Health AI.

This module provides functionality for loading and managing triage protocols.
"""

def load_protocol_database():
    """
    Load the protocol database with simplified Schmitt-Thompson-style protocols.
    
    Returns:
        Dictionary of protocol objects
    """
    # In a real implementation, this would load from a database or file
    # For the prototype, we'll define a few sample protocols
    
    protocols = {
        "abdominal_pain": {
            "id": "abdominal_pain",
            "title": "Abdominal Pain",
            "search_words": ["abdominal pain", "stomach pain", "belly pain", "tummy ache"],
            
            "initial_assessment_questions": [
                {
                    "id": "iaq_1",
                    "text": "When did the pain first start?"
                },
                {
                    "id": "iaq_2",
                    "text": "On a scale of 0 to 10, with 10 being the worst pain imaginable, how would you rate your pain right now?"
                },
                {
                    "id": "iaq_3",
                    "text": "Has the pain been constant, or does it come and go?"
                },
                {
                    "id": "iaq_4",
                    "text": "Where exactly is the pain located?"
                }
            ],
            
            "triage_questions": {
                "call_911_now": [
                    {
                        "id": "call_911_now_0",
                        "text": "Are you having difficulty breathing or shortness of breath?",
                        "positive_criteria": "yes",
                        "symptom_description": "Difficulty breathing"
                    },
                    {
                        "id": "call_911_now_1",
                        "text": "Have you fainted or lost consciousness?",
                        "positive_criteria": "yes",
                        "symptom_description": "Loss of consciousness"
                    }
                ],
                "go_to_ed_now": [
                    {
                        "id": "go_to_ed_now_0",
                        "text": "Is your pain severe (8-10 on a scale of 0-10)?",
                        "positive_criteria": "yes",
                        "symptom_description": "Severe abdominal pain"
                    },
                    {
                        "id": "go_to_ed_now_1",
                        "text": "Have you noticed any blood in your stool or vomit?",
                        "positive_criteria": "yes",
                        "symptom_description": "Blood in stool or vomit"
                    }
                ],
                "see_today_in_office": [
                    {
                        "id": "see_today_in_office_0",
                        "text": "Have you had any nausea or vomiting?",
                        "positive_criteria": "yes",
                        "symptom_description": "Nausea or vomiting"
                    },
                    {
                        "id": "see_today_in_office_1",
                        "text": "Do you have a fever between 100.4°F and 102°F (38°C and 39°C)?",
                        "positive_criteria": "yes",
                        "symptom_description": "Moderate fever"
                    }
                ],
                "home_care": [
                    {
                        "id": "home_care_0",
                        "text": "Have you had similar symptoms in the past that went away on their own?",
                        "positive_criteria": "yes",
                        "symptom_description": "Recurrent self-resolving symptoms"
                    },
                    {
                        "id": "home_care_1",
                        "text": "Is the pain mild (1-3 on a scale of 0-10)?",
                        "positive_criteria": "yes",
                        "symptom_description": "Mild abdominal pain"
                    }
                ]
            },
            
            "potential_diagnoses": [
                {
                    "name": "Gastroenteritis",
                    "base_confidence": 60,
                    "required_symptoms": ["abdominal pain"],
                    "supporting_symptoms": ["nausea", "vomiting", "diarrhea"],
                    "contradicting_symptoms": ["severe pain", "blood"],
                    "expected_acuity": "see_today_in_office",
                    "symptom_weight": 10,
                    "contradiction_weight": 20
                },
                {
                    "name": "Appendicitis",
                    "base_confidence": 40,
                    "required_symptoms": ["abdominal pain", "right lower"],
                    "supporting_symptoms": ["nausea", "fever", "worsening"],
                    "contradicting_symptoms": ["diarrhea", "recurrent"],
                    "expected_acuity": "go_to_ed_now",
                    "symptom_weight": 15,
                    "contradiction_weight": 25
                }
            ]
        },
        
        # Additional protocols would be defined here
        "headache": {
            "id": "headache",
            "title": "Headache",
            "search_words": ["headache", "head pain", "migraine"],
            
            "initial_assessment_questions": [
                {
                    "id": "iaq_1",
                    "text": "When did the headache start?"
                },
                {
                    "id": "iaq_2",
                    "text": "On a scale of 0 to 10, with 10 being the worst pain imaginable, how would you rate your headache?"
                },
                {
                    "id": "iaq_3",
                    "text": "Where is the pain located? Is it on one side, both sides, or all over?"
                },
                {
                    "id": "iaq_4",
                    "text": "Have you had similar headaches before?"
                }
            ],
            
            "triage_questions": {
                "call_911_now": [
                    {
                        "id": "call_911_now_0",
                        "text": "Is this the worst headache of your life that came on suddenly?",
                        "positive_criteria": "yes",
                        "symptom_description": "Thunderclap headache"
                    },
                    {
                        "id": "call_911_now_1",
                        "text": "Do you have a stiff neck, fever, and sensitivity to light?",
                        "positive_criteria": "yes",
                        "symptom_description": "Meningeal signs"
                    }
                ],
                "go_to_ed_now": [
                    {
                        "id": "go_to_ed_now_0",
                        "text": "Do you have weakness, numbness, or difficulty speaking?",
                        "positive_criteria": "yes",
                        "symptom_description": "Neurological symptoms"
                    },
                    {
                        "id": "go_to_ed_now_1",
                        "text": "Did the headache start after a head injury?",
                        "positive_criteria": "yes",
                        "symptom_description": "Post-traumatic headache"
                    }
                ],
                "see_today_in_office": [
                    {
                        "id": "see_today_in_office_0",
                        "text": "Have you had a fever with this headache?",
                        "positive_criteria": "yes",
                        "symptom_description": "Fever"
                    },
                    {
                        "id": "see_today_in_office_1",
                        "text": "Is your vision affected, such as seeing flashing lights or blind spots?",
                        "positive_criteria": "yes",
                        "symptom_description": "Visual disturbances"
                    }
                ],
                "home_care": [
                    {
                        "id": "home_care_0",
                        "text": "Is this similar to headaches you've had before that responded to over-the-counter medication?",
                        "positive_criteria": "yes",
                        "symptom_description": "Typical headache pattern"
                    },
                    {
                        "id": "home_care_1",
                        "text": "Is the pain mild to moderate (1-6 on a scale of 0-10)?",
                        "positive_criteria": "yes",
                        "symptom_description": "Mild to moderate pain"
                    }
                ]
            },
            
            "potential_diagnoses": [
                {
                    "name": "Migraine",
                    "base_confidence": 50,
                    "required_symptoms": ["headache"],
                    "supporting_symptoms": ["one-sided", "visual disturbances", "nausea"],
                    "contradicting_symptoms": ["fever", "trauma"],
                    "expected_acuity": "see_today_in_office",
                    "symptom_weight": 10,
                    "contradiction_weight": 20
                },
                {
                    "name": "Tension Headache",
                    "base_confidence": 60,
                    "required_symptoms": ["headache"],
                    "supporting_symptoms": ["both sides", "pressure", "mild to moderate"],
                    "contradicting_symptoms": ["severe pain", "neurological symptoms"],
                    "expected_acuity": "home_care",
                    "symptom_weight": 10,
                    "contradiction_weight": 15
                }
            ]
        },
        
        "fever": {
            "id": "fever",
            "title": "Fever",
            "search_words": ["fever", "high temperature", "feeling hot"],
            
            "initial_assessment_questions": [
                {
                    "id": "iaq_1",
                    "text": "When did the fever start?"
                },
                {
                    "id": "iaq_2",
                    "text": "What is your temperature, if you've measured it?"
                },
                {
                    "id": "iaq_3",
                    "text": "Have you taken any medication to reduce the fever?"
                },
                {
                    "id": "iaq_4",
                    "text": "Do you have any other symptoms along with the fever?"
                }
            ],
            
            "triage_questions": {
                "call_911_now": [
                    {
                        "id": "call_911_now_0",
                        "text": "Do you have a fever above 104°F (40°C) that's not responding to medication?",
                        "positive_criteria": "yes",
                        "symptom_description": "Very high fever"
                    },
                    {
                        "id": "call_911_now_1",
                        "text": "Do you have a stiff neck, severe headache, and confusion?",
                        "positive_criteria": "yes",
                        "symptom_description": "Meningeal signs"
                    }
                ],
                "go_to_ed_now": [
                    {
                        "id": "go_to_ed_now_0",
                        "text": "Do you have a rash that doesn't fade when pressed with a glass?",
                        "positive_criteria": "yes",
                        "symptom_description": "Non-blanching rash"
                    },
                    {
                        "id": "go_to_ed_now_1",
                        "text": "Are you experiencing severe shortness of breath?",
                        "positive_criteria": "yes",
                        "symptom_description": "Respiratory distress"
                    }
                ],
                "see_today_in_office": [
                    {
                        "id": "see_today_in_office_0",
                        "text": "Have you had a fever for more than 3 days?",
                        "positive_criteria": "yes",
                        "symptom_description": "Persistent fever"
                    },
                    {
                        "id": "see_today_in_office_1",
                        "text": "Do you have pain when urinating or frequent urination?",
                        "positive_criteria": "yes",
                        "symptom_description": "Urinary symptoms"
                    }
                ],
                "home_care": [
                    {
                        "id": "home_care_0",
                        "text": "Is your temperature below 101°F (38.3°C) and responding to over-the-counter medication?",
                        "positive_criteria": "yes",
                        "symptom_description": "Low-grade fever"
                    },
                    {
                        "id": "home_care_1",
                        "text": "Are you able to drink fluids and stay hydrated?",
                        "positive_criteria": "yes",
                        "symptom_description": "Maintaining hydration"
                    }
                ]
            },
            
            "potential_diagnoses": [
                {
                    "name": "Viral Infection",
                    "base_confidence": 70,
                    "required_symptoms": ["fever"],
                    "supporting_symptoms": ["cough", "sore throat", "body aches"],
                    "contradicting_symptoms": ["urinary symptoms", "localized pain"],
                    "expected_acuity": "home_care",
                    "symptom_weight": 10,
                    "contradiction_weight": 15
                },
                {
                    "name": "Urinary Tract Infection",
                    "base_confidence": 40,
                    "required_symptoms": ["fever"],
                    "supporting_symptoms": ["urinary symptoms", "lower abdominal pain"],
                    "contradicting_symptoms": ["cough", "sore throat"],
                    "expected_acuity": "see_today_in_office",
                    "symptom_weight": 15,
                    "contradiction_weight": 20
                }
            ]
        }
    }
    
    return protocols


class ProtocolSelector:
    """
    Class for selecting appropriate protocols based on chief complaints.
    """
    
    def __init__(self, protocol_database):
        """
        Initialize the protocol selector with a database of protocols.
        
        Args:
            protocol_database: Dictionary of protocol objects
        """
        self.protocol_database = protocol_database
    
    def find_matching_protocols(self, chief_complaint):
        """
        Find protocols that match the chief complaint.
        
        Args:
            chief_complaint: String containing the patient's chief complaint
            
        Returns:
            List of protocol IDs that match the chief complaint, sorted by relevance
        """
        chief_complaint = chief_complaint.lower()
        matches = []
        
        # Check each protocol for matching search words
        for protocol_id, protocol in self.protocol_database.items():
            for search_word in protocol["search_words"]:
                if search_word.lower() in chief_complaint:
                    matches.append(protocol_id)
                    break
        
        # In a more sophisticated implementation, we would score and rank matches
        # For now, we'll just return the list of matches
        return matches
