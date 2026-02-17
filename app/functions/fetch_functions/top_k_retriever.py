import numpy as np
from app.models.e5_large_embedding_generator import e5_embed
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)
logger.addHandler(logging.StreamHandler())

def retrieve_similar_documents(
    query_text,  
    faiss_index, 
    meta=None, 
    top_k=5
):
    """
    Retrieve the most similar items from a FAISS index based on a text query.

    Args:
        query_text (str): The search query.
        model (SentenceTransformer): The embedding model.
        faiss_index (faiss.Index): The FAISS index (field or content).
        index_to_meta (dict, optional): Metadata for content embeddings (e.g., doc_id, field).
        top_k (int): Number of top results to return.

    Returns:
        list of dicts: Top-k matches with similarity scores and metadata (if available).
    """

      # Return an empty list instead of failing
    
     # If query_text is a list, embed each word; else, embed the string as a single query
    if isinstance(query_text, list):
        query_embeddings = e5_embed(query_text, is_query=True)
        query_embeddings = query_embeddings.cpu().numpy().astype(np.float32)
        query_embeddings = query_embeddings / np.linalg.norm(query_embeddings, axis=1, keepdims=True)
        # Search for each word embedding, collect all results
        all_distances, all_indices = faiss_index.search(query_embeddings, top_k)
        results = []
        for word_idx, (distances, indices) in enumerate(zip(all_distances, all_indices)):
            for i, idx in enumerate(indices):
                result = {
                    "query_word": query_text[word_idx],
                    "rank": i + 1,
                    "faiss_index": idx,
                    "score": float(distances[i])
                }
                if meta and idx in meta:
                    result.update(meta[idx])
                results.append(result)
        return results
    
    else:
        query_embedding = e5_embed([query_text], is_query=True)
        query_embedding = query_embedding.cpu().numpy().astype(np.float32)
        query_embedding = query_embedding.reshape(1, -1)  # Reshape to 2D array for FAISS
        normalized_query_embedding = query_embedding / np.linalg.norm(query_embedding, axis=1, keepdims=True)
        
        # Search FAISS index
        distances, indices = faiss_index.search(normalized_query_embedding, top_k)
        valid_scores = [score for score in distances[0] if score > -1e38]
        #print(f"Number of valid results: {len(valid_scores)}")


        results = []
        for i, idx in enumerate(indices[0]):
            result = {
                "rank": i + 1,
                "faiss_index": idx,
                "score": float(distances[0][i])
            }

            # Attach metadata if available (e.g., for content search)
            if meta and idx in meta:
                result.update(meta[idx])

            results.append(result)

        logger.info(f"Top-k-:{results}")
        return results
