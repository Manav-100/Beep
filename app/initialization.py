# initialization.py
from app.functions.data_loader import connect_to_mongodb, fetch_data, enrich_data_with_embeddings, save_enriched_data_to_mongodb
from app.functions.embedding_generator import generate_field_name_embeddings
from app.functions.faiss_index_generator import build_faiss_index
from app.models.e5_large_embedding_generator import e5_embed
from pymongo import MongoClient 

import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)
logger.addHandler(logging.StreamHandler())


def setup_database_selector(mongo_cluster_link, embedding_dim):
    client = MongoClient(mongo_cluster_link)
    exclude = {"admin", "local", "config"}
    db_names = [db for db in client.list_database_names() if db not in exclude]

    db_embeddings = e5_embed(db_names)
    data=list(zip(db_names,db_embeddings))

    documents=[]
    for db_name, embedding in data:
        data_dict = {
            "name": db_name,
            "embedding": embedding.tolist()
        }
        documents.append(data_dict)

    db_index, db_meta = build_faiss_index(
        documents,
        embedding_dim,
        type="field",  
    )

    return db_index, db_meta



def setup_embedding_system(database_name,collection_name, embedding_dim,):

    

    collection = connect_to_mongodb(database_name, collection_name)
    
    # Load or create content embeddings 
    if collection.find_one({"content_embeddings": {"$exists": True}}):
        logger.info("content_embeddings exist")
        enriched_data = [
            {
                "data": {k: v for k, v in record.items() if k not in ["content_embeddings"]},
                "content_embeddings": record.get("content_embeddings", {})
            }
            for record in collection.find()
        ]
    else:
        raw_data = fetch_data(collection)
        enriched_data = enrich_data_with_embeddings(raw_data, verbose=True)
        save_enriched_data_to_mongodb(collection, enriched_data)

    # Load or create field name embeddings
    field_collection = connect_to_mongodb(database_name, collection_name, field_collection=True)
    if field_collection.count_documents({}) == 0:
        field_names = [field for field in enriched_data[0]["data"].keys()]
        field_name_embeddings = generate_field_name_embeddings(field_names, verbose=True)
        field_collection.insert_many([{"name": field.upper(), "embedding": emb} for field, emb in field_name_embeddings.items()])
    else:
        field_name_embeddings = {doc["name"]: doc["embedding"] for doc in field_collection.find()}

    # Build FAISS index for fields
    field_index, field_meta = build_faiss_index(field_name_embeddings, embedding_dim, type="field")
    
    return  collection,enriched_data, field_index, field_meta
