import os
from dotenv import load_dotenv
load_dotenv()
from transformers import AutoTokenizer, AutoModel
import torch

embedding_model_name = os.getenv("TEXT_EMBEDDING_MODEL")
tokenizer = AutoTokenizer.from_pretrained(embedding_model_name)
model = AutoModel.from_pretrained(embedding_model_name)
embedding_dim = model.config.hidden_size

# Move to GPU if available
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model = model.to(device)


def e5_embed(texts):
   
    
    # Tokenize
    batch = tokenizer(texts, padding=True, truncation=True, return_tensors="pt").to(device)
    
    # Forward pass
    with torch.no_grad():
        outputs = model(**batch)
        embeddings = outputs.last_hidden_state

        # Mean pooling
        attention_mask = batch['attention_mask']
        mask = attention_mask.unsqueeze(-1).expand(embeddings.size()).float()
        masked_embeddings = embeddings * mask
        summed = torch.sum(masked_embeddings, 1)
        counts = torch.clamp(mask.sum(1), min=1e-9)
        mean_pooled = summed / counts

    return mean_pooled.cpu()


