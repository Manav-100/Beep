from app.models.e5_large_embedding_generator import e5_embed
from tqdm import tqdm
def generate_field_name_embeddings(field_names,verbose=False):
    """
    Generate embeddings for all field names.

    Args:
        field_names (list): List of field names.
        model (SentenceTransformer): Hugging Face model instance for embedding generation.

    Returns:
        dict: Dictionary of field names and their embeddings.
    """
    field_embeddings = {}
    embedding = e5_embed(field_names)
    if embedding is not None:
        field_names=tqdm(field_names) if verbose else field_names
        for i, field in enumerate(field_names):
            field_embeddings[field] = embedding[i].tolist()
    else:
        print(f"Failed to generate embedding for field: {field}")

    return field_embeddings



# Generate embeddings for text-based content (excluding numerical fields)
def generate_content_embeddings(record,verbose=False):
    record=tqdm(record.items()) if verbose else record.items()
    token_list = []
    
    field_list = []
    content_embeddings = {}
    for field, value in record:
        # skip fields agent_id, _id, and metadata
        if field in ["agent_id", "_id", "meta_data"]:
            continue
        if isinstance(value, str):
            print(f"Processing field: {field}, value type: {type(value)}, value: {value}") 
            prefixed_text = f"{field.upper()}: {value}"
            field_list.append(field)
            token_list.append(prefixed_text)
            
            #log
    embedding= e5_embed(token_list)        
        
    if embedding is not None:
        embedding = embedding.cpu().numpy()
        i=0
        for field in field_list:
            content_embeddings[field] = embedding[i].tolist()
            i+=1
    else:
        print(f"❌ Failed to generate embedding for field '{field}' with value '{value}'.")
        
    return content_embeddings
