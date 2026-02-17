import numpy as np
import faiss
import random
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)
logger.addHandler(logging.StreamHandler())


def normalize_matrix(matrix):
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    return matrix / norms


def build_faiss_index(data,embedding_dim,type="field", verbose=False):

    content_meta = {}
    field_name_meta = {}
    database_meta={}
    all_content_embeddings = []
    all_field_embeddings = []
    

    '''if type == "database":
        database_index=faiss.IndexFlatIP(embedding_dim)

        for database_name,embedding_array in data.items:
            if isinstance(embedding_array, (list, np.ndarray)):

                database_embedding_np = np.array(embedding_array, dtype=np.float32).reshape(1, -1)
                full_database_matrix = np.vstack(database_embedding_np)
                full_database_matrix = normalize_matrix(full_database_matrix)
                database_meta[len(database_meta)]={
                    "database_name":database_name
                }
        database_index.add(full_field_matrix)
        return  field_name_index, database_meta'''


    #creating field name index
    if type == "field":
        field_name_index = faiss.IndexFlatIP(embedding_dim)


        if isinstance(data, dict):  # <- new case: field_name_embeddings
            items = data.items()
        else:  # fallback for old list of dicts
            items = [(record["name"], record["embedding"]) for record in data]

        for field_name, embedding_array in items:

            
            if isinstance(embedding_array, (list, np.ndarray)):
                field_embedding_np = np.array(embedding_array, dtype=np.float32).reshape(1, -1)
                all_field_embeddings.append(field_embedding_np)
                field_name_meta[len(field_name_meta)] = {
                    "field_name": field_name
                }


        if not all_field_embeddings:
            raise ValueError("No valid field name embeddings found for indexing.")

        full_field_matrix = np.vstack(all_field_embeddings)
        full_field_matrix = normalize_matrix(full_field_matrix)
        field_name_index.add(full_field_matrix)
        return  field_name_index, field_name_meta
    #creating content index

    if type == "content":
         
        data = [
            record for record in data 
            if isinstance(record.get("data"), dict) 
        ]

        # Optional: handle case where no valid records are left
        if not data:
            raise ValueError("No valid records with sufficient number of fields.")

        # Pick one valid record randomly to determine cluster count
        selected_record = random.choice(data)
        count = len(selected_record["data"]) -3
        logger.info(count)
        


        for record in data:
            doc_id = record.get("data", {}).get("_id")
            content_embeddings = record.get("content_embeddings", {})

            if not doc_id or not content_embeddings:
                continue

            for field_name, embedding_array in content_embeddings.items():
                if isinstance(embedding_array, (list, np.ndarray)):
                    content_embedding_np = np.array(embedding_array, dtype=np.float32).reshape(1, -1)
                    all_content_embeddings.append(content_embedding_np)
                    content_meta[len(content_meta)] = {
                        "doc_id": doc_id,
                        "field": field_name
                    }

        

        # Stack and add content embeddings
        if not all_content_embeddings:
            raise ValueError("No valid content embeddings found for indexing.")

        #print(f"Total content embeddings going into FAISS: {len(all_content_embeddings)}")
        full_content_matrix = np.vstack(all_content_embeddings)
        full_content_matrix = normalize_matrix(full_content_matrix)

        # Build IVFFlat index for content
        num_clusters = count
        quantizer = faiss.IndexFlatIP(embedding_dim)
        content_index = faiss.IndexIVFFlat(quantizer, embedding_dim, num_clusters, faiss.METRIC_INNER_PRODUCT)

        content_index.train(full_content_matrix)
        content_index.add(full_content_matrix)
        content_index.nprobe = 10

        return  content_index, content_meta
