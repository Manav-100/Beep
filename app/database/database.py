from pymongo import MongoClient
import os
from neo4j import GraphDatabase
from app.models.e5_large_embedding_generator import e5_embed
from dotenv import load_dotenv
load_dotenv()

# neo4j connection
NEO4J_URL=os.getenv("NEO4J_URL")
NEO4J_USER=os.getenv("NEO4J_USER")
NEO4J_PASSWORD=os.getenv("NEO4J_PASSWORD")
driver = GraphDatabase.driver(NEO4J_URL, auth=(NEO4J_USER, NEO4J_PASSWORD))

#mongo connection
MONGO_URL=os.getenv("MONGO_URL")
client = MongoClient(MONGO_URL)
db = client["Beep"]
collection = db.associates


def save_general_data(associate_id, service, data_list):
    collection.update_one(
        {"associateId": associate_id},
        {"$set": {f"services.{service}.general": data_list}},
        upsert=True
    )


def save_associate_general_data(associate_id, service, data_list):
    collection.update_one(
        {"associateId": associate_id},
        {"$set": {f"services.{service}.associate.general": data_list}},
        upsert=True
    )


def save_associate_general_data(associate_id, service, data_list):
    collection.update_one(
        {"associateId": associate_id},
        {"$set": {f"services.{service}.associate.general": data_list}},
        upsert=True
    )



def create_vector_index(tx):

    tx.run("""CREATE VECTOR INDEX AssociateIndex IF NOT EXISTS
    FOR (n:Associate) ON (n.embedding)
    OPTIONS {
      indexConfig: {
        `vector.dimensions`: 1024,
        `vector.similarity_function`: 'cosine'
      }
    }""")

    tx.run("""
    CREATE VECTOR INDEX ServiceInstanceIndex IF NOT EXISTS
    FOR (n:ServiceInstance) ON (n.embedding)
    OPTIONS {
      indexConfig: {
        `vector.dimensions`: 1024,
        `vector.similarity_function`: 'cosine'
      }
    }
    """)

    tx.run("""
    CREATE VECTOR INDEX AssociateDescriptionIndex IF NOT EXISTS
    FOR (a:Associate) ON (a.associate_description_embedding) 
    OPTIONS {
        indexConfig: {
            `vector.dimensions`: 1024,
            `vector.similarity_function`: 'cosine'
        }
    }
    """)

    tx.run("""
    CREATE VECTOR INDEX LocationIndex IF NOT EXISTS
    FOR (n:Location) ON (n.embedding)
    OPTIONS {
      indexConfig: {
        `vector.dimensions`: 1024,
        `vector.similarity_function`: 'cosine'
      }
    }
    """)


def create_service_templates(tx):
  
    templates = [
        {"name": "fetch", "description": "Provides user info from assosciated assosciates"},
        {"name": "book", "description": "Allows users to reserve tickets, slots or rides"},
        {"name": "buy", "description": "Allows purchase of products or items"},
        {"name": "pay", "description": "Allows online payments for services or products"},
        {"name": "live_service","description": "Allows services which are to be provided in real life"},
        {"name": "text_search", "description": "Allows users to search for user data from associates"}
    ]
    for template in templates:
        tx.run(
            "MERGE (s:ServiceTemplate {name: $name}) SET s.description = $description",
            name=template["name"],
            description=template["description"]
        )

def create_field_templates(tx):
    fields = [
        {"name": "product", "data_type": "String","services": ["buy"]},
        {"name": "price", "data_type": "number","services": ["buy", "pay", "live_service", "book"]},
        {"name": "quantity", "data_type": "number","services": ["buy","book", "live_service"]},
        {"name": "date", "data_type": "date","services": ["book", "pay", "live_service"]},
        {"name": "time", "data_type": "time","services": ["book", "pay", "live_service"]},
        {"name": "product_service_description", "data_type": "String","services":  ["buy", "live_service","book"]},
        {"name": "image_url", "data_type": "String","services": [ "buy", "live_service", "book"]},
        {"name": "show", "data_type": "String","services": ["book"]},
        {"name": "dynamic_fields", "data_type": "list","services": ["fetch"]}

    ]
    for field in fields:
        # Merge FieldTemplate node
        tx.run(
            """
            MERGE (f:FieldTemplate {name: $name})
            SET f.type = $type
            """,
            name=field["name"], type=field["data_type"], services=field["services"]
        )
        # Link FieldTemplate to ServiceTemplate nodes
        for service in field["services"]:
            tx.run(
            """
            MATCH (f:FieldTemplate {name: $field_name})
            MATCH (s:ServiceTemplate {name: $service_name})
            MERGE (f)-[:USED_IN]->(s)
            """,
            field_name=field["name"],
            service_name=service
            )

def create_location_hierarchy(tx):
    locations = [
        {"name": "India", "type": "country"},
        {"name": "Kerala", "type": "state", "parent": "India"},
        {"name": "Kochi", "type": "city", "parent": "Kerala"},
        {"name": "Thiruvananthapuram", "type": "city", "parent": "Kerala"},
        {"name": "Aluva", "type": "area", "parent": "Kochi"}
    ]
    for loc in locations:
        embedding = e5_embed(loc["name"]).tolist()[0]
        tx.run("MERGE (:Location {name: $name, type: $type, embedding:$embedding})", name=loc["name"], type=loc["type"],embedding=embedding)
        if "parent" in loc:
            tx.run(
                """
                MATCH (child:Location {name: $child_name})
                MATCH (parent:Location {name: $parent_name})
                MERGE (child)-[:LOCATED_IN]->(parent)
                """,
                child_name=loc["name"],
                parent_name=loc["parent"],
            )