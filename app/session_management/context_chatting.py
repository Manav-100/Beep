import uuid
from datetime import datetime, timezone,timedelta
from pymongo import MongoClient
from config import mongo_cluster_link
import re

# MongoDB setup
client = MongoClient(mongo_cluster_link)
db = client["agent_manav"]
sessions_collection = db["sessions_context"]

# HuggingFace InferenceClient setup

sessions_collection.create_index([("timestamp", -1)])
def validate_session_id(session_id):
    """Ensures session ID format is valid before querying MongoDB."""
    if not re.match(r"^[a-f0-9-]{36}$", session_id):  # UUID format check
        raise ValueError("Invalid session ID format")


# Generate a random session ID (UUID) and current timestamp
def create_session():
    session_id = str(uuid.uuid4())
    session_data = {
        "session_id": session_id,
        "timestamp": datetime.now(timezone.utc),
        "field_responded":False,
        "content_responded":False,
        "context": [],
        "field_name":None,
        "open_chat_enabled":False,
        "turn_count":0,
        "associate_name":None,
        "service_name":"START",
        "service_in_line":None,
        "chat_in_line":None
              }
    sessions_collection.insert_one(session_data)
    return session_id

def fetch_or_create_session():
    session = sessions_collection.find_one(
        sort=[("timestamp", -1)]
    )

    if not session or session.get("turn_count", 0) >=65 :
        print("Session expired!Creating new Session.....")
        return create_session()

    return session["session_id"]



# Add context to the current session
def add_context_to_session(session_id,context,role="user",**kwargs):

    field_responded=kwargs.get("field_responded",False)
    content_responded=kwargs.get("content_responded",False)
    field_name=kwargs.get("field_name",None)
    associate_name=kwargs.get("associate_name",None)
    service_name=kwargs.get("service_name",None)
    service_in_line=kwargs.get("service_in_line",None)
    chat_in_line=kwargs.get("chat_in_line",None)

    session = sessions_collection.find_one({"session_id": session_id})

    if session:
        open_chat_enabled=session["open_chat_enabled"]
        turn_count=session["turn_count"]+1
        
        if field_responded and content_responded and not open_chat_enabled:
            open_chat_enabled=True
            
        session["context"].append({
            "role":role,
            "content":context
        })
        sessions_collection.update_one(
            {"session_id": session_id},
            {"$set": 
             {
                 "context": session["context"],
                 "field_responded":field_responded,
                 "field_name":field_name,
                 "content_responded":content_responded,
                 "open_chat_enabled":open_chat_enabled,
                 "turn_count":turn_count,
                 "associate_name":associate_name,
                 "service_name":service_name,
                 "service_in_line":service_in_line,
                 "chat_in_line":chat_in_line



                 }},
        )

# Retrieve the context of the current session
def get_session_data(session_id):
    session = sessions_collection.find_one({"session_id": session_id})
    if session:
        context=(session["context"])
        field_name=session["field_name"]
        return context,session["field_responded"],field_name,session["content_responded"],session["associate_name"],session["service_name"],session["service_in_line"],session["chat_in_line"]
    return None

# Delete sessions that expired
async def cleanup_expired_sessions():
    expiration_time = datetime.now(timezone.utc) - timedelta(days=60)  
    sessions_collection.delete_many({"timestamp": {"$lt": expiration_time}})




