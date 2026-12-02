"""
Main application module for Health AI.

This module provides the entry point for running the Health AI voice-assisted
healthcare intake assistant.
"""

import asyncio
import os
import argparse
from pathlib import Path

# Try to load .env file if available
try:
    from dotenv import load_dotenv
    # Look for .env file in the current directory
    env_path = Path('.') / '.env'
    if env_path.exists():
        load_dotenv(dotenv_path=env_path)
        print("Loaded API key from .env file")
except ImportError:
    # python-dotenv is not installed, continue without it
    pass

from health_ai.core.protocols import load_protocol_database
from health_ai.voice.voice_agent import HealthAIVoiceAgent

async def main():
    """Main application entry point."""
    parser = argparse.ArgumentParser(description='Health AI Voice-Assisted Healthcare Intake Assistant')
    parser.add_argument('--api-key', help='OpenAI API key (alternatively, set OPENAI_API_KEY environment variable)')
    parser.add_argument('--patient-id', default='PAT-2024-0789', help='Patient ID')
    parser.add_argument('--visit-type', default='Initial Consultation', help='Visit type')
    args = parser.parse_args()

    # Set OpenAI API key from arguments or environment variable
    api_key = args.api_key or os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("Error: OpenAI API key not provided.")
        print("Please provide an API key using the --api-key argument or by setting the OPENAI_API_KEY environment variable.")
        return

    os.environ["OPENAI_API_KEY"] = api_key

    # Load protocol database
    protocol_database = load_protocol_database()

    # Set up patient info
    patient_info = {
        "patient_id": args.patient_id,
        "visit_type": args.visit_type,
    }

    print(f"Starting Health AI for patient {patient_info['patient_id']}")
    print(f"Visit type: {patient_info['visit_type']}")

    # Create Health AI voice agent
    health_ai = HealthAIVoiceAgent(protocol_database, patient_info)

    # Run the voice interaction
    await health_ai.run_voice_interaction()

if __name__ == "__main__":
    asyncio.run(main())
