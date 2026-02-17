from sentence_transformers import SentenceTransformer
# Initialize the SentenceTransformer model
from __main__ import model_name
model= SentenceTransformer(model_name)

# Generate embedding for text (field names or content)
def generate_sentence_transform_embedding(text, model):
    """
    Generate embeddings for the given text using Hugging Face's SentenceTransformer.

    Args:
        text (str): Input text to embed.
        model (SentenceTransformer): Hugging Face model instance for embedding generation.

    Returns:
        list: Embedding vector (list of floats).
    """
    try:
        # Generate the embedding using the model
        embedding = model.encode(text)
        print(f"generating embedding-- {embedding.tolist()}")  
        return embedding.tolist()  # Convert to list for compatibility
    except Exception as e:
        print(f"Error generating embedding for text '{text}': {e}")
        return None

# Precompute embeddings for field names



