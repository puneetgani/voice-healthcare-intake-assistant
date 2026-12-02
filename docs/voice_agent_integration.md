# Voice Agent Integration

This document outlines the implementation of voice interaction capabilities for the Health AI voice-assisted healthcare intake assistant using the OpenAI Voice Agent SDK.

## 1. Overview

The voice agent integration will connect our previously developed components (triage clinical logic and report generation system) with voice interaction capabilities, allowing patients to interact with the Health AI system through natural conversation. The implementation will use the OpenAI Voice Agent SDK to handle:

1. Speech-to-text conversion of patient input
2. Processing of text through our clinical triage logic
3. Text-to-speech conversion of system responses

## 2. Architecture

The voice integration architecture follows the VoicePipeline pattern from the OpenAI Voice Agent SDK:

```
┌─────────────────┐     ┌─────────────────────────────────────┐     ┌─────────────────┐
│                 │     │                                     │     │                 │
│  Audio Input    │────▶│  Voice Pipeline                     │────▶│  Audio Output   │
│  (Patient)      │     │  1. Speech-to-text                  │     │  (Patient)      │
│                 │     │  2. Health AI Triage Logic          │     │                 │
│                 │     │  3. Text-to-speech                  │     │                 │
└─────────────────┘     └─────────────────────────────────────┘     └─────────────────┘
```

## 3. Implementation

### 3.1 Dependencies

```python
# Core dependencies
import asyncio
import numpy as np
import sounddevice as sd
from datetime import datetime

# OpenAI Voice Agent SDK
from agents import Agent, function_tool
from agents.voice import (
    AudioInput,
    SingleAgentVoiceWorkflow,
    VoicePipeline
)

# Our Health AI components
from health_ai.triage import TriageAssessment, ProtocolSelector
from health_ai.report import AIReportGenerator
```

### 3.2 Health AI Agent Definition

```python
class HealthAITools:
    """Tools for the Health AI agent to use during triage assessment."""
    
    def __init__(self, protocol_database, patient_info=None):
        self.protocol_database = protocol_database
        self.protocol_selector = ProtocolSelector(protocol_database)
        self.current_protocol = None
        self.triage_assessment = None
        self.report_generator = None
        self.conversation_state = "greeting"
        self.chief_complaint = None
        self.patient_responses = {}
        self.patient_info = patient_info or {}
    
    @function_tool
    def process_chief_complaint(self, complaint: str) -> str:
        """
        Process the patient's chief complaint and select appropriate protocol.
        
        Args:
            complaint: The patient's description of their main health concern
            
        Returns:
            Response confirming receipt of the complaint and next steps
        """
        self.chief_complaint = complaint
        
        # Find matching protocols
        potential_protocols = self.protocol_selector.find_matching_protocols(complaint)
        
        if not potential_protocols:
            return "I'm sorry, I couldn't determine your health concern from what you shared. Could you please describe your symptoms in more detail?"
        
        # Select the most relevant protocol
        protocol_id = potential_protocols[0]
        self.current_protocol = self.protocol_database[protocol_id]
        self.triage_assessment = TriageAssessment(self.current_protocol)
        
        # Prepare initial assessment questions
        initial_questions = self.triage_assessment.get_initial_assessment_questions()
        if initial_questions:
            first_question = initial_questions[0]["text"]
            return f"I understand you're experiencing {self.current_protocol['title']}. {first_question}"
        else:
            # No initial questions, move to triage questions
            next_question = self.triage_assessment.get_next_question()
            if next_question:
                return f"I understand you're experiencing {self.current_protocol['title']}. {next_question['text']}"
            
        return f"I understand you're experiencing {self.current_protocol['title']}. Could you tell me more about your symptoms?"
    
    @function_tool
    def process_patient_response(self, response: str, context: str = None) -> str:
        """
        Process the patient's response to a question and determine next steps.
        
        Args:
            response: The patient's response to the current question
            context: Optional context about which question is being answered
            
        Returns:
            Next question or assessment result
        """
        if not self.triage_assessment:
            return "I need to understand your main health concern first. What brings you in today?"
        
        # Track the current question being answered
        if self.conversation_state == "initial_assessment":
            # Process initial assessment question
            question_index = self.patient_responses.get("current_iaq_index", 0)
            initial_questions = self.triage_assessment.get_initial_assessment_questions()
            
            if question_index < len(initial_questions):
                question = initial_questions[question_index]
                question_id = question["id"]
                self.patient_responses[question_id] = response
                
                # Move to next question
                next_index = question_index + 1
                self.patient_responses["current_iaq_index"] = next_index
                
                if next_index < len(initial_questions):
                    next_question = initial_questions[next_index]
                    return next_question["text"]
                else:
                    # Initial assessment complete, move to triage questions
                    self.conversation_state = "triage_questions"
                    next_question = self.triage_assessment.get_next_question()
                    if next_question:
                        return next_question["text"]
            
        elif self.conversation_state == "triage_questions":
            # Process triage question
            current_question = self.patient_responses.get("current_triage_question")
            
            if current_question:
                # Process the response to the current question
                self.triage_assessment.process_response(current_question["id"], response)
                
                # Get next question
                next_question = self.triage_assessment.get_next_question()
                if next_question:
                    self.patient_responses["current_triage_question"] = next_question
                    return next_question["text"]
                else:
                    # Assessment complete, generate report
                    self.conversation_state = "report_generation"
                    return self.generate_assessment_report()
            else:
                # First triage question
                next_question = self.triage_assessment.get_next_question()
                if next_question:
                    self.patient_responses["current_triage_question"] = next_question
                    return next_question["text"]
        
        elif self.conversation_state == "report_generation":
            # Already generated report, handle any follow-up
            return "Is there anything else you'd like to add or ask about your assessment?"
            
        else:
            # Default to starting the initial assessment
            self.conversation_state = "initial_assessment"
            self.patient_responses["current_iaq_index"] = 0
            
            initial_questions = self.triage_assessment.get_initial_assessment_questions()
            if initial_questions:
                return initial_questions[0]["text"]
            else:
                # No initial questions, move to triage questions
                self.conversation_state = "triage_questions"
                next_question = self.triage_assessment.get_next_question()
                if next_question:
                    self.patient_responses["current_triage_question"] = next_question
                    return next_question["text"]
        
        # Fallback
        return "I'm not sure what to ask next. Let's start over. What is your main health concern today?"
    
    @function_tool
    def generate_assessment_report(self) -> str:
        """
        Generate a clinical assessment report based on the triage assessment.
        
        Returns:
            Summary of the assessment report
        """
        if not self.triage_assessment or not self.triage_assessment.assessment_complete:
            return "I don't have enough information to generate a report yet."
        
        # Create report generator
        self.report_generator = AIReportGenerator(self.triage_assessment, self.patient_info)
        report_data = self.report_generator.generate_report()
        
        # Get disposition and urgency
        disposition = self.triage_assessment.get_final_disposition()
        urgency_level = disposition["level"]
        
        # Format a verbal summary of the report
        primary_symptom = report_data["clinical_info"]["key_symptoms"]["primary"]["description"]
        location = report_data["clinical_info"]["key_symptoms"]["primary"].get("location", "unspecified location")
        duration = report_data["clinical_info"]["key_symptoms"]["primary"].get("duration", "unspecified duration")
        
        # Get top diagnoses
        diagnoses_text = ""
        if report_data["clinical_info"]["diagnosis_probabilities"]:
            top_diagnoses = report_data["clinical_info"]["diagnosis_probabilities"][:2]  # Top 2 diagnoses
            diagnoses_text = "Possible conditions include "
            for i, diagnosis in enumerate(top_diagnoses):
                if i > 0:
                    diagnoses_text += " and "
                diagnoses_text += f"{diagnosis['name']} ({diagnosis['confidence']}% confidence)"
        
        # Get recommendation
        recommendation = report_data["clinical_info"]["ai_recommendation"]
        
        # Build verbal summary
        summary = f"""
        Thank you for answering all these questions. Based on your responses about {primary_symptom} in {location} for {duration}, I've created a summary report for your healthcare team.
        
        This appears to be a {disposition['description']} situation. {diagnoses_text}.
        
        My recommendation is {recommendation['action']} with {recommendation['urgency']}.
        
        {recommendation['details']}
        
        This report is now ready for your healthcare provider to review. Is there anything else you'd like to add before we finish?
        """
        
        return summary.strip()


def create_health_ai_agent(protocol_database, patient_info=None):
    """
    Create a Health AI agent with the necessary tools and instructions.
    
    Args:
        protocol_database: Database of triage protocols
        patient_info: Optional patient information
        
    Returns:
        Configured Agent instance
    """
    # Create tools
    health_ai_tools = HealthAITools(protocol_database, patient_info)
    
    # Define the agent
    agent = Agent(
        name="Health AI",
        instructions="""
        You are Health AI, an advanced voice-assisted healthcare intake assistant. Your goal is to intake patient 
        information through natural voice conversation, using clinically accepted triage protocols to ask 
        symptom-specific questions, assess severity, and determine urgency.
        
        Follow these guidelines:
        1. Begin by greeting the patient and asking for their main health concern
        2. Listen carefully to their chief complaint and select the appropriate protocol
        3. Ask follow-up questions to assess pain severity, location, duration, and associated symptoms
        4. Maintain a conversational, empathetic tone throughout the interaction
        5. Dynamically adjust questions based on patient responses
        6. Generate a structured medical report when assessment is complete
        7. Provide clear next steps based on the urgency level determined
        
        Remember to be empathetic, clear, and professional. Patients may be anxious or in distress, so maintain
        a calming and reassuring tone while gathering the necessary clinical information.
        """,
        model="gpt-4o-mini",
        tools=[
            health_ai_tools.process_chief_complaint,
            health_ai_tools.process_patient_response,
            health_ai_tools.generate_assessment_report
        ]
    )
    
    return agent
```

### 3.3 Voice Pipeline Implementation

```python
async def setup_voice_pipeline(protocol_database, patient_info=None):
    """
    Set up the voice pipeline for the Health AI system.
    
    Args:
        protocol_database: Database of triage protocols
        patient_info: Optional patient information
        
    Returns:
        Configured VoicePipeline instance
    """
    # Create the Health AI agent
    agent = create_health_ai_agent(protocol_database, patient_info)
    
    # Create the voice workflow
    workflow = SingleAgentVoiceWorkflow(agent)
    
    # Create the voice pipeline
    pipeline = VoicePipeline(workflow=workflow)
    
    return pipeline


async def run_voice_interaction(pipeline, input_device=None, output_device=None):
    """
    Run the voice interaction session.
    
    Args:
        pipeline: Configured VoicePipeline instance
        input_device: Optional input device index
        output_device: Optional output device index
    """
    print("Starting Health AI voice interaction...")
    print("Speak clearly and wait for responses.")
    print("Press Ctrl+C to exit.")
    
    try:
        # Set up audio input (microphone)
        # In a real implementation, this would use the microphone
        # For testing, we'll use a simulated input
        
        # Get available audio devices
        print("\nAvailable audio devices:")
        devices = sd.query_devices()
        for i, device in enumerate(devices):
            print(f"{i}: {device['name']}")
        
        # Select input and output devices
        if input_device is None:
            input_device = sd.default.device[0]
            print(f"Using default input device: {devices[input_device]['name']}")
        
        if output_device is None:
            output_device = sd.default.device[1]
            print(f"Using default output device: {devices[output_device]['name']}")
        
        # Configure audio parameters
        samplerate = 24000
        channels = 1
        
        # Create audio stream for output
        output_stream = sd.OutputStream(
            samplerate=samplerate,
            device=output_device,
            channels=channels,
            dtype=np.int16
        )
        output_stream.start()
        
        # Function to handle microphone input
        def audio_callback(indata, frames, time, status):
            # Process the audio data
            audio_input = AudioInput(buffer=indata.copy())
            asyncio.create_task(process_audio(audio_input))
        
        # Function to process audio input
        async def process_audio(audio_input):
            # Run the pipeline with the audio input
            result = await pipeline.run(audio_input)
            
            # Play the audio output
            async for event in result.stream():
                if event.type == "voice_stream_event_audio":
                    output_stream.write(event.data)
        
        # Start the input stream
        with sd.InputStream(
            samplerate=samplerate,
            device=input_device,
            channels=channels,
            callback=audi
(Content truncated due to size limit. Use line ranges to read in chunks)