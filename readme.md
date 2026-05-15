# Emarillion

## A Fabula Ultima GM toolkit

Goal of this project: To create a locally hosted web application that can run a voice based LLM to listen to a GM running the tabletop roleplaying game Fabula Ultima. The tool should be able to listen to the story, then when an encounter is about to occur, create customized adversaries for the party of players to battle against that are fitting for all the material that led up to the encounter.

This project will be completed in a few major phases as outlined below:

1. Create the web application to facilitate running an encounter, as well as saving information locally. (IN PROCESS)
    a. Streamlit will handle the front-end UI. The home page will have pages to navigate to that facilitate different objectives:
        i. Character Builder: Allows the user to build a Player Character, in accordance with the Fabula Ultima rules.
        ii. Adversary Builder: Allows the user to build an enemy Adversary, in accordance with teh Fabula Ultima rules.
        iii. Adversary Reference: Allows the user to browse the a pre-populated listing that has some already baked in adversaries, as well as any adversaries the user has saved locally.
        iv. Combat Dashboard: Allows the user to design a combat, and then run it, allowing the user to track adversary and character stats, as well as special move usage and other related metacurrencies for the game.
        v. Ema: Short for Emarillion. They are the AI Agent powered by a voice-based LLM that can listen to the user talk and build context for what may eventually lead to a combat, in which the Agent sets up an encounter that matches what has been building narratively. This will be fleshed out more in step 2 and 3.
    b. FastAPI (Possibly Flask) will be the backend API that talks to a locally hosted LLM:
        i. Should be able to handle the basics like: GET /health, GET /models (returns available models), POST /generate (accepts a prompt, model name, maybe even a json; Then returns the parsed json)
        ii. Should also utilize Pydantic to validate the input payloads and output schemas
        iii. Be able to handle error in the middleware (LLM timeouts, invalid JSON from the model, missing model, connection errors, etc.)
        iv. Logging and request tracing (log incoming prompts, model responses, latency, errors)
        v. /transcribe: accepting audio chunks
        vi. /adversary: endpoint for returning mock JSON
        vii. /context: store/retrieve story context

2. Flesh out Ema. Ema should have the following capabilities:
    a. Start listening button: After enabling this, the agent should start making a live transcript of whatever the GM is saying.
    b. Live transcript window: Should populate with text that is transcribed from whatever the user is saying.
    c. 'Generate Combat' button, which looks over the material that leads up to the incoming combat via the transcript. This well be fleshed out more in step 3.
    d. JSON viewer for adversary output
    e. Session state to store story context.

3. Integrate local LLM:
    a. Add LLM inference endpoint:
        i. /generate -> sends prompt to lcal LLM
        ii. /adversary -> calls /generate internally
        iii. JSON schema validation
        iv. Error handling + retries

4. Improve Accuracy with Fine-Tuning + RAG:
    a. Collect/Synthesize training data:
        i. GM transcripts
        ii. Encounter descriptions
        iii. Correct adversary outputs
        iv. Story -> adversary pairs
    b. Fine-tune model:
        i. LoRA/QLoRA
        ii. Instruction tuning on adversary schema
        iii. Style tuning for Fabula Ultima
    c. RAG for Rulebook grounding:
        i. Embed Fabula Ultima rules; train LLM to retrieve relevant values
        ii. Reference adversary templates
        iii. Utilize Encounter design guidelines; generate adversaries consistently in line with mechanics
    d. Evaluate + iterate:
        i. Accuracy of stat blocks
        ii. Thematic consistency
        iii. Difficulty scaling
        iv. Encounter detection reliability