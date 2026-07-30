# Emarillion

## A Fabula Ultima GM toolkit

Goal of this project: To create a locally hosted web application that can run a voice based LLM to listen to a GM running the tabletop roleplaying game Fabula Ultima. The tool should be able to listen to the story, then when an encounter is about to occur, create customized adversaries for the party of players to battle against that are fitting for all the material that led up to the encounter.

This project will be completed in a few major phases as outlined below:

1. Create the web application to facilitate running an encounter, as well as saving information locally. (IN PROCESS)
    1. Streamlit will handle the front-end UI. The home page will have pages to navigate to that facilitate different objectives:
        - Character Builder: Allows the user to build a Player Character, in accordance with the Fabula Ultima rules.
        - Adversary Builder: Allows the user to build an enemy Adversary, in accordance with teh Fabula Ultima rules.
        - Adversary Reference: Allows the user to browse the a pre-populated listing that has some already baked in adversaries, as well as any adversaries the user has saved locally.
        - Combat Dashboard: Allows the user to design a combat, and then run it, allowing the user to track adversary and character stats, as well as special move usage and other related metacurrencies for the game.
        - Ema: Short for Emarillion. They are the AI Agent powered by a voice-based LLM that can listen to the user talk and build context for what may eventually lead to a combat, in which the Agent sets up an encounter that matches what has been building narratively. This will be fleshed out more in step 2 and 3.
    2. FastAPI (Possibly Flask) will be the backend API that talks to a locally hosted LLM:
        - Should be able to handle the basics like: GET /health, GET /models (returns available models), POST /generate (accepts a prompt, model name, maybe even a json; Then returns the parsed json)
        - Should also utilize Pydantic to validate the input payloads and output schemas
        - Be able to handle error in the middleware (LLM timeouts, invalid JSON from the model, missing model, connection errors, etc.)
        - Logging and request tracing (log incoming prompts, model responses, latency, errors)
        - /transcribe: accepting audio chunks
        - /adversary: endpoint for returning mock JSON
        - /context: store/retrieve story context

2. Flesh out Ema. Ema should have the following capabilities:
    1. Start listening button: After enabling this, the agent should start making a live transcript of whatever the GM is saying.
    2. Live transcript window: Should populate with text that is transcribed from whatever the user is saying.
    3. 'Generate Combat' button, which looks over the material that leads up to the incoming combat via the transcript. This well be fleshed out more in step 3.
    4. JSON viewer for adversary output
    5. Session state to store story context.

3. Integrate local LLM:
    1. Add LLM inference endpoint:
        - /generate -> sends prompt to lcal LLM
        - /adversary -> calls /generate internally
        - JSON schema validation
        - Error handling + retries

4. Improve Accuracy with Fine-Tuning + RAG:
    1. Collect/Synthesize training data:
        - GM transcripts
        - Encounter descriptions
        - Correct adversary outputs
        - Story -> adversary pairs
    2. Fine-tune model:
        - LoRA/QLoRA
        - Instruction tuning on adversary schema
        - Style tuning for Fabula Ultima
    3. RAG for Rulebook grounding:
        - Embed Fabula Ultima rules; train LLM to retrieve relevant values
        - Reference adversary templates
        - Utilize Encounter design guidelines; generate adversaries consistently in line with mechanics
    4. Evaluate + iterate:
        - Accuracy of stat blocks
        - Thematic consistency
        - Difficulty scaling
        - Encounter detection reliability

## Run locally (development)

Quick steps to run the backend API and the Streamlit frontend locally for development.

1. Create and activate a Python virtual environment, then install dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
pip install -r frontend/requirements.txt
```

2. Start the backend (FastAPI + uvicorn):

```powershell
uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

3. In another terminal, start the Streamlit frontend:

```powershell
streamlit run frontend/app.py
```

4. Verify the backend health endpoint in a browser or with curl:

```powershell
curl http://127.0.0.1:8000/health
```

Notes:
- The Streamlit frontend currently reads the same SQLite file directly for development convenience. In future iterations the frontend will call the backend over HTTP.
- If you prefer the frontend to call the backend APIs, update the pages in `frontend/pages/` to use `requests` against the API endpoints.
