from app.functions.data_loader import connect_to_mongodb, fetch_data, enrich_data_with_embeddings, save_enriched_data_to_mongodb
from app.functions.embedding_generator import generate_field_name_embeddings
from app.functions.faiss_index_generator import build_faiss_index
from app.models.e5_large_embedding_generator import e5_embed
from pymongo import MongoClient

def setup_database_selector(mongo_cluster_link, embedding_dim):
    """Sets up database selection embeddings and builds FAISS index."""
    client = MongoClient(mongo_cluster_link)
    db_names = [db for db in client.list_database_names() if db not in {"admin", "local", "config"}]

    db_embeddings = e5_embed(db_names)
    documents = [{"name": db, "embedding": embedding.tolist()} for db, embedding in zip(db_names, db_embeddings)]

    return build_faiss_index(documents, embedding_dim, type="field")

def setup_embedding_system(database_name, collection_name, embedding_dim):
    """Initializes embedding system for content & fields."""

    collection = connect_to_mongodb(database_name, collection_name)

    if collection.find_one({"content_embeddings": {"$exists": True}}):
        enriched_data = [{**record, "content_embeddings": record.get("content_embeddings", {})} for record in collection.find()]
    else:
        enriched_data = enrich_data_with_embeddings(fetch_data(collection))
        save_enriched_data_to_mongodb(collection, enriched_data)

    field_collection = connect_to_mongodb(database_name, collection_name, field_collection=True)

    if field_collection.count_documents({}) == 0:
        field_names = [field for field in enriched_data[0]["data"].keys()]
        field_name_embeddings = generate_field_name_embeddings(field_names)
        field_collection.insert_many([{"name": field, "embedding": emb} for field, emb in field_name_embeddings.items()])
    else:
        field_name_embeddings = {doc["name"]: doc["embedding"] for doc in field_collection.find()}

    return collection, enriched_data, *build_faiss_index(field_name_embeddings, embedding_dim, type="field")