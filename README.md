# Health AI: Voice-Assisted Healthcare Intake Assistant

A prototype system for patient intake through natural voice conversation, using simplified Schmitt-Thompson triage protocols.

## Project Structure

```
health_ai/
├── __init__.py          # Package initialization
├── __main__.py          # Main entry point
├── core/                # Core functionality
│   ├── __init__.py
│   ├── protocols.py     # Triage protocols and protocol selection
│   ├── triage.py        # Triage assessment logic
│   └── report.py        # Report generation
├── voice/               # Voice interaction
│   ├── __init__.py
│   └── voice_agent.py   # Voice agent integration
└── docs/                # Documentation
    ├── ai_report_generation.md
    ├── final_solution.md
    ├── schmitt_thompson_research.md
    ├── system_testing.md
    ├── todo.md
    ├── triage_clinical_logic.md
    ├── voice_agent_integration.md
    ├── voice_ai_research.md
    └── voice_interaction_flow.md
```

## Getting Started

1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

2. Set your OpenAI API key:

   Option 1: Using environment variables
   ```
   export OPENAI_API_KEY='your-api-key'
   ```

   Option 2: Using a .env file
   ```
   # Copy the example file
   cp .env.example .env

   # Edit the .env file and add your API key
   nano .env
   ```

3. Run the application:
   ```
   python -m health_ai
   ```

## Features

- Natural voice conversation for patient intake
- Simplified Schmitt-Thompson triage protocols
- AI-powered medical report generation
- Urgency assessment and recommendations

## Documentation

See the `docs/` directory for detailed documentation on each component of the system.


## Data and models

Data, models, credentials, and any patient or clinical records are not included in this repository.
