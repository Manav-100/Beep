from fastapi import FastAPI, HTTPException
from contextvars import ContextVar
from utils.logging_setup import setup_logger  

app = FastAPI()
active_requests = ContextVar("active_requests", default=0)
logger = setup_logger("api_logs")

@app.get("/status")
async def get_status():
    """Returns the API health status."""
    try:
        request_count = active_requests.get()
        return {"status": "running", "active_requests": request_count}
    except Exception as e:
        logger.error(f"Error fetching status: {e}")
        raise HTTPException(status_code=500, detail="Server error")