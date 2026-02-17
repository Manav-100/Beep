import uvicorn
import os
import json
import uuid
import traceback
import openai
from openai import AsyncOpenAI
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, RootModel
from typing import List, Any, Dict
from fastapi.middleware.cors import CORSMiddleware

# --- Your existing agent and registration imports ---
from app.beep_agents import beep_agent
from agents import Runner, RunResult  # <-- FIX 1: Import RunResult
from agents.memory.openai_conversations_session import OpenAIConversationsSession
from app.registration.registration import registration as AssociateRegistration
from app.database.database import driver

# ==============================================================================
# 1. Define Pydantic Models
# ==============================================================================
class FieldInstanceItem(RootModel[Dict[str, Any]]):
    pass

class ServiceItem(BaseModel):
    associate_service_description: str
    service_type: str
    field_instances: List[FieldInstanceItem]

class AssociateRegistrationModel(BaseModel):
    name: str
    associate_description: str
    image: str
    type: str
    location: str
    services: List[ServiceItem]

class QueryRequest(BaseModel):
    query: str

class QueryResponse(BaseModel):
    response: Any

# ==============================================================================
# 2. FastAPI App and Agent Setup
# ==============================================================================
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

base_dir = os.path.dirname(__file__)
ui_dir = os.path.join(base_dir, "ui")
static_dir = os.path.join(ui_dir, "static")
os.makedirs(static_dir, exist_ok=True)

app.mount("/static", StaticFiles(directory=static_dir), name="static")

custom_openai_client = AsyncOpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    timeout=120.0,
)

agent_runner = Runner()
agent_session = OpenAIConversationsSession(openai_client=custom_openai_client)


# ==============================================================================
# 3. API Endpoints
# ==============================================================================

@app.get("/", response_class=HTMLResponse)
async def get_landing_page():
    return FileResponse(os.path.join(ui_dir, "index.html"))

@app.get("/register", response_class=HTMLResponse)
async def get_register_page():
    return FileResponse(os.path.join(ui_dir, "register.html"))

@app.post("/api/query", response_model=QueryResponse)
async def handle_query(request: QueryRequest):
    print(f"Received query: {request.query}")
    try:
        agent_output = await agent_runner.run(
            starting_agent=beep_agent,
            input=request.query,
            session=agent_session
        )

        final_response = None

        # --- FIX 2: Extract the final text from the RunResult object ---
        # The agent returns a complex object; we only need the final text string.
        if isinstance(agent_output, RunResult) and agent_output.final_output:
            # This is the expected successful outcome
            response_text = agent_output.final_output
            # We wrap it in the structure the frontend expects
            final_response = { "response": { "data_to_present": response_text } }
        else:
            # Fallback for unexpected agent outputs
            print(f"⚠️ Agent returned an unexpected object type: {type(agent_output)}")
            final_response = { "response": { "data_to_present": "Sorry, the agent returned an unexpected response format." } }

        print(f"Agent response being sent to client: {final_response}")
        return QueryResponse(response=final_response)

    except openai.APITimeoutError as e:
        print(f"🔴 OpenAI API Timeout: {e}")
        traceback.print_exc()
        return QueryResponse(response={"response": {"data_to_present": "Connection to the AI service timed out. Please check your network connection and firewall settings, then try again."}})
    except Exception as e:
        print(f"🔴 An error occurred during agent execution: {e}")
        traceback.print_exc()
        return QueryResponse(response={"response": {"data_to_present": f"Sorry, an internal server error occurred: {e}"}})

@app.post("/api/register")
async def handle_registration(associate_data: AssociateRegistrationModel):
    try:
        data = associate_data.model_dump()
        data["associate_id"] = str(uuid.uuid4())
        print("--- Received Validated Registration Data ---")
        print(json.dumps(data, indent=2))

        reg = AssociateRegistration(data)
        with driver.session() as session:
            session.execute_write(reg.register_associate)
        reg.register_associate_data()

        print(f"✅ Associate '{data['name']}' registration complete.")
        return {
            "message": f"Associate '{data['name']}' registered successfully!",
            "associate_id": data["associate_id"]
        }
    except Exception as e:
        print(f"🔴 Registration failed: {e}")
        return {"detail": f"An error occurred during registration: {str(e)}"}

# ==============================================================================
# 4. Run the Server
# ==============================================================================
if __name__ == "__main__":
    print("Starting FastAPI server at http://127.0.0.1:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)

