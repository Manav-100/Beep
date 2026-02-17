from neo4j import GraphDatabase
from datetime import datetime
import pandas as pd
import os
from collections.abc import Mapping
from pymongo import MongoClient
from app.models.e5_large_embedding_generator import e5_embed
import uuid
import json
import pdfplumber
import magic
from dotenv import load_dotenv
load_dotenv()

mongo_cluster_link=os.getenv("mongo_cluster_link")

def detect_file_format(file):
    if hasattr(file, 'name'):
        filename = file.name.lower()
        if filename.endswith(".csv"):
            return 'csv'
        elif filename.endswith(".xlsx") or filename.endswith(".xls"):
            return 'excel'
        elif filename.endswith(".json"):
            return 'json'
        elif filename.endswith(".pdf"):
            return 'pdf'
        elif filename.endswith(".txt"):
            return 'text'
    # Fallback: use MIME type detection
    try:
        file.seek(0)
        mime = magic.Magic(mime=True)
        file_type = mime.from_buffer(file.read(2048))
        file.seek(0)
    except Exception as e:
        print(f"enter a proper file: {e}")
        return 'unknown'
    
    if 'csv' in file_type:
        return 'csv'
    elif 'excel' in file_type:
        return 'excel'
    elif 'json' in file_type:
        return 'json'
    elif 'pdf' in file_type:
        return 'pdf'
    elif 'text' in file_type:
        return 'text'
    else:
        raise ValueError(f"Unsupported file type: {file_type}")


def ingest_csv(file):
    file.seek(0)
    df = pd.read_csv(file)
    return df.to_dict(orient='records')

def ingest_excel(file):
    file.seek(0)
    df = pd.read_excel(file)
    return df.to_dict(orient='records')

def ingest_json(file):
    file.seek(0)
    data = json.load(file)
    return data

def ingest_pdf(file):
    file.seek(0)
    with pdfplumber.open(file) as pdf:
        text = "\n".join([page.extract_text() for page in pdf.pages if page.extract_text()])
    return [{'content': text}]

def ingest_text(file):
    file.seek(0)
    text = file.read()
    if isinstance(text, bytes):
        text = text.decode('utf-8')
    return [{'content': text}]


def ingest_file(file):
    file_format = detect_file_format(file)
    if file_format == 'csv':
        return ingest_csv(file)
    elif file_format == 'excel':
        return ingest_excel(file)
    elif file_format == 'json':
        return ingest_json(file)
    elif file_format == 'pdf':
        return ingest_pdf(file)
    elif file_format == 'text':
        return ingest_text(file)
    else:
        raise ValueError(f"Unsupported file format: {file_format}")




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





NEO4J_URI=os.getenv("NEO4J_URL")
NEO4J_USER=os.getenv("NEO4J_USER")
NEO4J_PASSWORD=os.getenv("NEO4J_PASSWORD")
driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))

client=MongoClient(mongo_cluster_link)
instance_db=client["beep_instances"]
assosciation_db=client["beep_associations"]

class registration():

    def __init__(self,associate_data):
        self.associate_data=associate_data

    def register_associate(self,tx):

        associate_id=self.associate_data["associate_id"]
        name=self.associate_data["name"]
        associate_type=self.associate_data["type"]
        location_name= self.associate_data["location"]
        services=self.associate_data["services"]
        image= self.associate_data["image"]
        description = self.associate_data["associate_description"]
        associate_description_embedding = e5_embed([description]).tolist()[0]
        

        associate_name_embedding = e5_embed([name]).tolist()[0]

        for service in services:
            if service.get("service_type") == "text_search":
                if service.get("field_instances"):
                    for field_instance in service["field_instances"]:
                        if field_instance.get("active") is True:
                            search_active=True
                        else:
                            search_active=False


        tx.run(
            """
            CREATE (a:Associate {
                aID: $id,
                name: $name,
                image: $image,
                embedding: $associate_name_embedding,
                description: $associate_description,
                associate_description_embedding: $associate_description_embedding,
                createdAt: datetime($createdAt),
                associate_type: $type,
                search_active: $search_active
            })
            WITH a
            CALL apoc.create.addLabels(a, [$subtypeLabel]) YIELD node
            MATCH (l:Location {name: $location})
            MERGE (a)-[:LOCATED_IN]->(l)
            """,
            id=associate_id,
            name=name,
            image=image,
            createdAt=datetime.utcnow().isoformat(),
            associate_name_embedding=associate_name_embedding,
            associate_description_embedding=associate_description_embedding,
            type=associate_type,
            location=location_name,
            associate_description=description,
            subtypeLabel= "person" if associate_type.lower() == "person" else "public_entity",
            search_active=search_active

        )

        # Step 2: Attach Services and Fields
        for service in services:
            service_id = str(uuid.uuid4())
            service["service_id"]=service_id
            associate_service_description =service["associate_service_description"]
            associate_service_description_embedding = e5_embed([associate_service_description]).tolist()[0]
            service_type = service["service_type"]
            field_instances = service.get("field_instances", [])
            field_names = field_instances[0].keys()

            
        

            tx.run(
                """
                MATCH (a:Associate {aID: $aid})
                MATCH (st:ServiceTemplate {name: $stype})
                CREATE (si:ServiceInstance {associate_service_description: $associate_service_description,embedding: $associate_service_description_embedding, createdAt: datetime($createdAt),sID:$service_id})
                MERGE (a)-[:PROVIDES]->(st)
                MERGE (a)-[:OFFERS]->(si)
                MERGE (si)-[:INSTANCE_OF]->(st)
                """,
                aid=associate_id,
                service_id=service_id,
                associate_service_description=associate_service_description,
                associate_service_description_embedding=associate_service_description_embedding,
                stype=service_type,
                createdAt=datetime.utcnow().isoformat()
            )

            for field in field_names:
                tx.run(
                    """
                    MATCH (a:Associate {aID: $aid})-[:OFFERS]->(si:ServiceInstance {sID: $service_id})
                    MATCH (ft:FieldTemplate {name: $fname})
                    MERGE (si)-[:USES_FIELD]->(ft)
                    """,
                    aid=associate_id,
                    service_id=service_id,
                    fname=field 
                )

    def flatten_dict(self,d, parent_key='', sep='.'):
        """Recursively flattens a nested dictionary."""
        items = []
        for k, v in d.items():
            new_key = f"{parent_key}{sep}{k}" if parent_key else k
            if isinstance(v, Mapping):
                items.extend(self.flatten_dict(v, new_key, sep=sep).items())
            else:
                items.append((new_key, v))
        return dict(items)
        

    def generate_assosciation_embeddings(self,assosciation_data):
        try:
            data=ingest_file(assosciation_data)
        except Exception as e:
            print(f"Error ingesting association data: {e}")
            return []
        new_records = []
        for service_instance in data:
            flat_record = self.flatten_dict(service_instance)
            token_list = []
            field_list = []
            record= {}
            for field, value in flat_record.items():
                # Convert int and bool to string for embedding
                if isinstance(value, (str, int, bool)):
                    prefixed_text = f"{field}: {value}"
                    field_list.append(field)
                    token_list.append(prefixed_text)

            if token_list:
                embedding = e5_embed(token_list).tolist()
                if embedding is not None:
                    embedding = embedding.numpy()
                    # Store embedding for each field in the record
                    for idx, field in enumerate(field_list):
                        record[field] = {
                            "value": flat_record[field],
                            "embedding": embedding[idx] if len(embedding) > idx else None
                        }
                    new_records.append(record)
                else:
                    print(f"❌ Failed to generate embedding for fields: {field_list}")
            else:
                print("No suitable fields found for embedding.")

        return new_records

    

    

        
    def register_associate_data(self):
        """
        Saves associate data to MongoDB.
        - 'fetch' services are stored in 'assosciation_db' (as before).
        - All other services ('buy', 'book', etc.) are stored as complete
        documents in collections named after their service_type
        (e.g., instance_db['buy'], instance_db['book']).
        """
        if not client:
            print("❌ MongoDB connection not available. Skipping data registration.")
            return

        associate_id = self.associate_data.get("associate_id")
        if not associate_id:
            print("❌ Cannot register data: associate_id is missing.")
            return

        # A set of fields that we want to create embeddings for
        # These should match the fields you want to do vector search on
        EMBEDDABLE_FIELDS = {
            "product",
            "show",
            "product_service_description",
        }

        db_services=["buy","book","live_service"]

        for service in self.associate_data.get("services", []):
            service_id = service.get("service_id")
            service_type = service.get("service_type")
            
            if not service_id or not service_type:
                print("⚠️ Skipping service: missing service_id or service_type.")
                continue

            if service_type == "fetch":
                # --- 'fetch' service logic (unchanged) ---
                assosciation_docs = service.get("field_instances", [])
                for assosciation_doc in assosciation_docs:
                    doc_data = assosciation_doc.get("dynamic_fields")
                    if doc_data:
                        embedded_assosciation_doc = self.generate_assosciation_embeddings(doc_data)
                        associate_collection = assosciation_db[str(associate_id)]
                        if embedded_assosciation_doc:
                            try:
                                associate_collection.insert_many(embedded_assosciation_doc)
                            except Exception as e:
                                print(f"Error inserting association data: {e}")
            
            if service_type in db_services:
                # --- 'buy', 'book', 'pay', etc. logic (NEW) ---
                try:
                    # Get the correct collection (e.g., instance_db["buy"])
                    collection = instance_db[service_type]
                    
                    fields_to_insert = []
                    field_instances = service.get("field_instances", [])
                    
                    for item_document in field_instances:
                        # 'item_document' is e.g., {"product": "biriyani", "price": 130}
                        
                        # Add the required IDs
                        item_document["associate_id"] = associate_id
                        item_document["service_id"] = service_id
                        
                        # --- Create embeddings sub-document ---
                        # We store all embeddings in a single 'embeddings' field
                        # This is what your Mongo Vector Index will use
                        item_document["embeddings"] = {}
                        
                        for key, value in item_document.items():
                            if key in EMBEDDABLE_FIELDS:
                                # Create embedding and store it
                                try:
                                    embedding = e5_embed([str(value)]).tolist()[0]
                                    item_document["embeddings"][key] = embedding
                                except Exception as e:
                                    print(f"⚠️ Failed to create embedding for {key}: {e}")
                        
                        fields_to_insert.append(item_document)

                    # Insert all items for this service in one batch
                    if fields_to_insert:
                        collection.insert_many(fields_to_insert)
                        
                except Exception as e:
                    print(f"❌ Error processing service_type '{service_type}': {e}")


