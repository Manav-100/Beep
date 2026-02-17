import os
from dotenv import load_dotenv

load_dotenv()
API_KEY=os.getenv("OPEN_AI_API_KEY")
MODEL_NAME=os.getenv("OPEN_AI_MODEl")

from langchain.chat_models import init_chat_model

model=init_chat_model(model=MODEL_NAME,model_provider="openai")
model_with_tools=model.bind_tools(tools=tools)