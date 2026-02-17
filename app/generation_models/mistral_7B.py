from huggingface_hub import InferenceClient
from app.session_management.context_chatting import get_session_data
from config import hugging_face_api_key
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)
logger.addHandler(logging.StreamHandler())


client = InferenceClient(api_key=
    hugging_face_api_key,
)


        

def generate_response(context: str, session_id: str,fetch=False,success=True):
    # Get the current session context

    retries = 3
    
    for attempt in range(retries):
        try:

            full_history,_,_,_,_,_,_,_=get_session_data(session_id)
        
            
            

            system_order="You are an agentic user assistant that does database operations and  provide deep analysis...Respond based on the given chat "
            history=full_history
            



            messages=[]
            messages.append({
                "role":"system",
                "content":system_order
            })

            messages.extend(history)
    
        
        
        
        
            # Make the API call to HuggingFace model
            completion = client.chat.completions.create(
                model="mistralai/Mistral-7B-Instruct-v0.3",
                messages=messages
            )
            
            # Extract and return the response from the completion
            response = completion['choices'][0]['message']['content']
            return response
        
        except Exception as e:
            logger.info(f"Error generating response: {e}")
            return None
