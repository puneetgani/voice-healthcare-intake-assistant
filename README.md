# Voice-assisted healthcare intake assistant

[![Python](https://img.shields.io/badge/python-3.x-3776AB?logo=python&logoColor=white)](https://www.python.org/)

A command-line healthcare intake assistant built with the OpenAI Agents SDK. It walks through a visit using Schmitt-Thompson-style triage prompts.

## Overview

Run the assistant with `python -m health_ai`. It reads `OPENAI_API_KEY` from the environment or `.env`, and accepts optional flags for the key, a patient id, and a visit type. The default patient id `PAT-2024-0789` is a **placeholder** for local demos, not a real patient. Some modules exist both under `health_ai/` and at the repo root (`core/`, `voice/`); prefer the package entry point `python -m health_ai`. Additional notes are in `docs/`.

This is a software prototype for education only.

## Features

- CLI intake session via the OpenAI Agents SDK
- Schmitt-Thompson-inspired triage prompts
- Optional `--api-key`, `--patient-id`, and `--visit-type` flags
- Package layout under `health_ai/` plus supporting `docs/`

## Tech stack

Python, OpenAI Agents SDK, `python-dotenv`.

## Project structure

```
.
├── health_ai/               # Preferred package (`python -m health_ai`)
├── core/                    # Root-level copy of some helpers
├── voice/                   # Root-level copy of some voice helpers
├── docs/
└── .env.example
```

## Setup

**Prerequisites:** Python 3 and an OpenAI API key.

```bash
git clone https://github.com/puneetgani/voice-healthcare-intake-assistant.git
cd voice-healthcare-intake-assistant
python -m venv .venv
source .venv/bin/activate
pip install python-dotenv openai
# Install the OpenAI Agents SDK and any other imports used by health_ai.
cp .env.example .env
```

`.env.example` uses a placeholder:

```bash
OPENAI_API_KEY=your-api-key-goes-here
```

Replace it with your key in the local `.env`. Do not commit `.env`.

## Usage

```bash
python -m health_ai
python -m health_ai --patient-id PAT-2024-0789 --visit-type follow-up
python -m health_ai --api-key YOUR_KEY
```

`PAT-2024-0789` is an example identifier only.

## Data & models

No patient records or model weights are included. You must supply `OPENAI_API_KEY`. Demo patient ids in the CLI are placeholders.

## Disclaimer

This project is for education and demonstration only. It is **not** a medical device and is **not for clinical use**. It does not provide professional medical advice or replace a clinician. Schmitt-Thompson-style prompts here are not a validated triage protocol.


Created by [Puneet Gani](https://github.com/puneetgani).
