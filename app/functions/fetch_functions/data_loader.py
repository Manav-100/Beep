from config import mongo_cluster_link
from pymongo import MongoClient
from app.models.e5_large_embedding_generator import e5_embed
import time
from tqdm import tqdm
from collections.abc import Mapping

# Connect to MongoDB
def connect_to_mongodb(associate_id):
    try:
        client = MongoClient(mongo_cluster_link, serverSelectionTimeoutMS=5000)
        db = client["Beep"]
        collection=db[associate_id]
        
    except Exception as e:
        print(f"Error connecting to MongoDB: {e}")
        time.sleep(5)  

    return collection  



def fetch_fields(collection):
    try:
        sample_record = collection.find_one()  # Get a single record as a sample
        if sample_record:
            # Exclude reserved fields (_id, metadata)
            return [key for key in sample_record.keys() if key not in ["_id", "metadata"]]
        else:
            print("No records found in the collection.")
            return []
    except Exception as e:
        print(f"Error fetching field names: {e}")
        return []

def fetch_data(collection):
    try:
        return list(collection.find({}))
    except Exception as e:
        print(f"Error fetching data: {e}")
        return []
    

    




    
def normalize_embeddings(data):
    normalized = []
    for record in data:
        embeddings = record.get("content_embeddings", {})
        valid = True
        for field, embedding in embeddings.items():
            if not isinstance(embedding, list):
                print(f"⚠️ Skipping record with invalid embedding for field '{field}'")
                valid = False
                break
        if valid:
            normalized.append(record)
    return normalized





