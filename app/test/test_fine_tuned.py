from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
import time
import torch
start_time = time.time()

model_path = "./koode_3/app/models/fine_tuned/flan_5/associate_service_splitter_1.6_mini/checkpoint-1080"

tokenizer = AutoTokenizer.from_pretrained(model_path,local_files_only=True)
model = AutoModelForSeq2SeqLM.from_pretrained(model_path,local_files_only=True)

import torch

base_commands = ["Exit", "Start", "Fetch", "Associate", "Change"]
available_commands = set()

# Add all case variations for each command word
for cmd in base_commands:
    available_commands.add(cmd.lower())
    available_commands.add(cmd.upper())
    available_commands.add(cmd.title())

def generate_response(text):
    
    # Tokenize input text
    inputs = tokenizer(text, return_tensors="pt", padding=True, truncation=True)

    # Generate output token IDs
    output_ids = model.generate(**inputs)[0]  # Get first generated sequence

    # Get logits for the generated sequence
    with torch.no_grad():
        outputs = model(**inputs, decoder_input_ids=output_ids.unsqueeze(0))  
        logits = outputs.logits  # Extract logits

    # Apply softmax to get probabilities
    confidence_scores = torch.nn.functional.softmax(logits, dim=-1)

    # Decode output text
    service = tokenizer.decode(output_ids, skip_special_tokens=True)
    return service
 
'''    # Filter probabilities only for available commands
    command_probs = {}
    for cmd in available_commands:
        cmd_token_id = tokenizer(cmd, return_tensors="pt")["input_ids"][0, 0].item()  # Get token ID
        command_probs[cmd] = confidence_scores[0, -1, cmd_token_id].item()  # Extract confidence for command

    best_command = max(command_probs, key=command_probs.get)  # Pick highest confidence intent
    return service.upper() if service in available_commands else None, command_probs
   #return best_command,command_probs'''


#prompt = "Classify the query into one of these categories: ['Start', 'Exit', 'Fetch', 'Change','Associate']. Query: " 
output=generate_response("use  hotel mariya to assign ") 
#service,associate,specified =output.split()
print(output)
#print(f"with confidence{confidence}")
end_time=time.time()
print(f"time taken:{end_time-start_time}..seconds")