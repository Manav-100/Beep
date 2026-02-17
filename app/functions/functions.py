from neo4j import GraphDatabase
import os
from dotenv import load_dotenv
from abc import ABC, abstractmethod
import re
import json
from openai import OpenAI
from app.models.e5_large_embedding_generator import e5_embed
from pymongo import MongoClient

# neo4j connection
NEO4J_URI = os.getenv("NEO4J_URL")
NEO4J_USER = os.getenv("NEO4J_USER")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD")
open_ai_api_key=os.getenv("OPEN_AI_API_KEY")
driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))

# mongo connection
mongo_cluster_link=os.getenv("mongo_cluster_link")
load_dotenv()
client=MongoClient(mongo_cluster_link)
instance_db=client["beep_instances"]
assosciation_db=client["beep_associations"]

class beep_functions():


    @classmethod
    def neo_search(cls, args: dict) -> str:
        """
        Searches Neo4j, returning associate details including location, all service descriptions,
        and IDs of service instances matching the requested serviceType. Correctly handles text_search logic.
        """
        if driver is None:
            return json.dumps([{"error": "Neo4j connection not available."}])

        data = args

        # --- 1. Get All Parameters ---
        service_type = data.get("service_type")
        associate_name = data.get("associate_name")
        service_request = data.get("service_request")
        location_name = data.get("location").lower() if data.get("location") else None
        associate_type = data.get("associate_type")

        if not service_type:
            return json.dumps([{"error": "Search failed: service_type is mandatory."}])

        params = {
            "serviceType": service_type,
            "locName": location_name.lower() if location_name else None,
            "assocType": associate_type,
        }

        cypher_query = []
        
        # --- Build WHERE conditions (to be used LATER) ---
        where_conditions = []
        if associate_type:
            where_conditions.append("assoc.associate_type = $assocType")
        if params["locName"]:
            where_conditions.append("""
                EXISTS {
                    MATCH (filter_loc:Location)
                    WHERE (filter_loc.name) = $locName AND (assoc)-[:LOCATED_IN*..]->(filter_loc)
                }
            """)

        # --- !! THIS IS THE MAIN LOGIC FIX !! ---
        
        if service_type == "text_search":
            #
            # --- PATH A: For TEXT_SEARCH (Search FIRST, then Filter) ---
            #
            if associate_name:
                print(f"Executing Neo4j Search (Text/Name): assoc_name = {associate_name}")
                params["name_embedding"] = e5_embed([associate_name]).tolist()[0]
                
                # 1. CALL vector index FIRST
                cypher_query.append("""
                CALL db.index.vector.queryNodes('AssociateIndex', 10, $name_embedding)
                YIELD node AS assoc, score AS assoc_score
                """)
                
                # 2. APPLY filters to the vector results
                if where_conditions:
                    cypher_query.append("WHERE " + " AND ".join(where_conditions))

                # 3. MATCH related data for the nodes that PASSED
                cypher_query.append("MATCH (assoc)-[:LOCATED_IN]->(loc:Location)")
                cypher_query.append("OPTIONAL MATCH (assoc)-[:OFFERS]->(all_si:ServiceInstance)")
                cypher_query.append("OPTIONAL MATCH (assoc)-[:OFFERS]->(relevant_si:ServiceInstance)-[:INSTANCE_OF]->(st:ServiceTemplate) WHERE st.name <> 'text_search'")

                # 4. RETURN
                cypher_query.append(
                    """
                    WITH assoc, loc, assoc_score,
                    COLLECT(DISTINCT relevant_si.sID) AS relevant_service_ids,
                    COLLECT(DISTINCT all_si.associate_service_description) AS all_service_descriptions
                    RETURN assoc.name AS name, assoc.aID AS aID, assoc.description AS description, loc.name AS location,
                           relevant_service_ids, all_service_descriptions, assoc_score
                    ORDER BY assoc_score DESC LIMIT 5
                    """
                )

            elif service_request: 
                print(f"Executing Neo4j Search (Text/Description): service_request = {service_request}")
                params["associate_description_embedding"] = e5_embed([service_request]).tolist()[0]
                
                # 1. CALL vector index FIRST
                cypher_query.append("""
                CALL db.index.vector.queryNodes('AssociateDescriptionIndex', 10, $associate_description_embedding)
                YIELD node AS assoc, score AS description_score
                """)
                
                # 2. APPLY filters to the vector results
                if where_conditions:
                    cypher_query.append("WHERE " + " AND ".join(where_conditions))

                # 3. MATCH related data for the nodes that PASSED
                cypher_query.append("MATCH (assoc)-[:LOCATED_IN]->(loc:Location)")
                cypher_query.append("OPTIONAL MATCH (assoc)-[:OFFERS]->(all_si:ServiceInstance)")
                cypher_query.append("OPTIONAL MATCH (assoc)-[:OFFERS]->(relevant_si:ServiceInstance)-[:INSTANCE_OF]->(st:ServiceTemplate) WHERE st.name <> 'text_search'")

                # 4. RETURN
                cypher_query.append(
                    """
                    WITH assoc, loc, description_score,
                    COLLECT(DISTINCT relevant_si.sID) AS relevant_service_ids,
                    COLLECT(DISTINCT all_si.associate_service_description) AS all_service_descriptions
                    RETURN DISTINCT assoc.name AS name, assoc.aID AS aID, assoc.description AS description, loc.name AS location,
                                    relevant_service_ids, all_service_descriptions, description_score
                    ORDER BY description_score DESC LIMIT 5
                    """
                )
            else:
                # Text search with filters only (no vector)
                print(f"Executing Neo4j Search (Text/Filter Only): type = {associate_type}, loc = {params['locName']}")
                
                # 1. MATCH associates who provide text_search (the original logic is fine here)
                cypher_query.append("MATCH (assoc:Associate)-[:PROVIDES]->(:ServiceTemplate {name: $serviceType})")
                
                # 2. APPLY filters
                if where_conditions:
                    cypher_query.append("WHERE " + " AND ".join(where_conditions))

                # 3. MATCH related data
                cypher_query.append("MATCH (assoc)-[:LOCATED_IN]->(loc:Location)")
                cypher_query.append("OPTIONAL MATCH (assoc)-[:OFFERS]->(all_si:ServiceInstance)")
                cypher_query.append("OPTIONAL MATCH (assoc)-[:OFFERS]->(relevant_si:ServiceInstance)-[:INSTANCE_OF]->(st:ServiceTemplate) WHERE st.name <> 'text_search'")
                
                # 4. RETURN
                cypher_query.append(
                    """
                    WITH assoc, loc,
                    COLLECT(DISTINCT relevant_si.sID) AS relevant_service_ids,
                    COLLECT(DISTINCT all_si.associate_service_description) AS all_service_descriptions
                    RETURN DISTINCT assoc.name AS name, assoc.aID AS aID, assoc.description AS description, loc.name AS location,
                                    relevant_service_ids, all_service_descriptions
                    LIMIT 5
                    """
                )

        else:
            #
            #
            print(f"Executing Neo4j Search (ServiceType): {service_type}")
            
            # 1. START with the filter
            cypher_query.append("MATCH (assoc:Associate)-[:PROVIDES]->(st:ServiceTemplate {name: $serviceType})")
            cypher_query.append("MATCH (assoc)-[:LOCATED_IN]->(loc:Location)")
            cypher_query.append("OPTIONAL MATCH (assoc)-[:OFFERS]->(relevant_si:ServiceInstance)-[:INSTANCE_OF]->(st)")
            cypher_query.append("OPTIONAL MATCH (assoc)-[:OFFERS]->(all_si:ServiceInstance)")
            cypher_query.append("WITH assoc, loc, st, relevant_si, all_si")
            
            # 2. APPLY filters
            if where_conditions:
                 cypher_query.append("WHERE " + " AND ".join(where_conditions))

            cypher_query.append(
                "WITH DISTINCT assoc, loc, " 
                "COLLECT(DISTINCT relevant_si.sID) AS relevant_service_ids, "
                "COLLECT(DISTINCT all_si.associate_service_description) AS all_service_descriptions"
            )
            
            # 3. Do vector search (if needed) and RETURN
            if associate_name:
                print(f"Executing Neo4j Search (Name): assoc_name = {associate_name}")
                params["name_embedding"] = e5_embed([associate_name]).tolist()[0]
                cypher_query.append("""
                CALL db.index.vector.queryNodes('AssociateIndex', 10, $name_embedding)
                YIELD node, score AS assoc_score
                WHERE elementId(node) = elementId(assoc)
                WITH assoc, loc, relevant_service_ids, all_service_descriptions, assoc_score
                """)
                
                # This is the logic from your original code
                if service_request:
                    print(f"Executing Neo4j Search (Sub-search): service_request = {service_request}")
                    params["service_embedding"] = e5_embed([service_request]).tolist()[0]
                    cypher_query.append("""
                    MATCH (assoc)-[:OFFERS]->(si:ServiceInstance)-[:INSTANCE_OF]->(:ServiceTemplate {name: $serviceType})
                    WITH assoc, loc, relevant_service_ids, all_service_descriptions, assoc_score, si, vector.similarity.cosine($service_embedding, si.embedding) AS si_score
                    WHERE si_score > 0.7
                    RETURN assoc.name AS name, assoc.aID AS aID, assoc.description AS description, loc.name AS location,
                           relevant_service_ids, all_service_descriptions,
                           si.sID AS matched_serviceID, si.service_instance_name AS serviceName, si_score
                    ORDER BY si_score DESC, assoc_score DESC LIMIT 5
                    """)
                else:
                    cypher_query.append("""
                    RETURN assoc.name AS name, assoc.aID AS aID, assoc.description AS description, loc.name AS location, 
                           relevant_service_ids, all_service_descriptions, assoc_score
                    ORDER BY assoc_score DESC LIMIT 5
                    """)
                    
            elif service_request:
                print(f"Executing Neo4j Search (Semantic): service_request = {service_request}")
                params["service_embedding"] = e5_embed([service_request]).tolist()[0]
                cypher_query.append("""
                MATCH (assoc)-[:OFFERS]->(si:ServiceInstance)-[:INSTANCE_OF]->(:ServiceTemplate {name: $serviceType})
                WITH assoc, loc, relevant_service_ids, all_service_descriptions, si, vector.similarity.cosine($service_embedding, si.embedding) AS score
                WHERE score > 0.7
                RETURN DISTINCT assoc.name AS name, assoc.aID AS aID, assoc.description AS description, loc.name AS location,
                                relevant_service_ids, all_service_descriptions,
                                si.sID AS matched_serviceID, score
                ORDER BY score DESC LIMIT 5
                """)
            else:
                # SCENARIO C: Filters Only
                print(f"Executing Neo4j Search (Filter Only): type = {service_type}, loc = {params['locName']}")
                cypher_query.append("""
                RETURN DISTINCT assoc.name AS name, assoc.aID AS aID, assoc.description AS description, loc.name AS location,
                                relevant_service_ids, all_service_descriptions
                LIMIT 5
                """)


        final_query = "\n".join(cypher_query)
        print("--- Final Cypher Query ---")
        print(final_query)
       
        print(f"service_type: {service_type}")
        print(f"associate_name: {associate_name}") 
        print(f"service_request: {service_request}")
        print(f"location: {location_name}")
        print(f"associate_type: {associate_type}")
        print(f"Params dict: {params}")
        print("=== END DEBUG ===")
        results = []
        try:
            with driver.session() as session:
                result = session.run(final_query, params)
                results = [record.data() for record in result]
                print(f"Neo4j query returned {len(results)} results.")

        except Exception as e:
            print(f"Error executing Cypher query: {e}")
            return json.dumps([{"error": f"Neo4j query failed: {e}"}])

        return json.dumps(results)


    


    @classmethod
    def mongo_search(cls, args: dict) -> str:
        """
        Searches MongoDB for service items using a full vector search and filter strategy.
        'args' is a dictionary from the fetch_service_field_tool call.
        """
        if instance_db is None:
            return json.dumps([{"error": "MongoDB connection not available."}])

        data = args  # 'args' is already the dictionary
        
        # --- 1. Get Core Fields ---
        service_type = data.get("service_type")
        associate_id = data.get("associate_id")
        service_id = data.get("service_id")

        if not service_type:
            return json.dumps([{"error": "mongo_search requires 'service_type' to know which collection to search."}])
        
        # -----------------------------------------------------------------
        # --- NEW LOGIC: Use a map to find the vector field ---
        # -----------------------------------------------------------------
        
        # This map defines the *primary* vector field for each service type.
        VECTOR_FIELD_MAP = {
            'buy': ['product','product_service_description'],
            'book': ['show','product_service_description'],
            'live_service': ['product_service_description'],
            
            # 'fetch' and 'pay' likely don't have a primary text search field
        }

        vector_field = None
        search_term = None
        # Try to find the primary vector field based on the service type
        possible_fields = VECTOR_FIELD_MAP.get(service_type) # e.g., 'product'

        for field in possible_fields:
            if data.get(field):
                vector_field = field
                search_term = data.get(field)
                break
            
    
        
        # --- 3. Build Filter Clause ---
        # This filter applies to all queries.
        filter_clause = {
            "associate_id": associate_id,
            "service_id": service_id
        }

        # Add all *other* fields as exact-match filters
        NON_VECTOR_FIELDS = ["date", "time", "seat", "quantity", "price"]
        
        for field in NON_VECTOR_FIELDS:
            if data.get(field):
                filter_clause[field] = data.get(field)
        
        print(f"Mongo Search Filter: {filter_clause}")

        # --- 4. Execute Query ---
        try:
            collection = instance_db[service_type]
            # --- Scenario A: Vector Search ---
            if vector_field:

                print(f"Executing Vector Search on {service_type}.{vector_field} for '{search_term}'")
                
                search_embedding = e5_embed([str(search_term)]).tolist()[0]
                vector_path = f"embeddings.{vector_field}"

                pipeline = [
                    {
                        "$vectorSearch": {
                            "index": f"{service_type}_vector_index", 
                            "path": vector_path,
                            "queryVector": search_embedding,
                            "numCandidates": 100,
                            "limit": 10,
                            "filter": filter_clause
                        }
                    },
                    {
                        "$project": {
                            "_id": 0,
                            "embeddings": 0,
                            "score": {"$meta": "vectorSearchScore"}
                        }
                    }
                ]
                
                # --- Scenario B: Filter-Only Search ---
            else:
                # This runs if no text search term was provided,
                # e.g., just "find tickets for 10am"
                print(f"Executing Filter-Only Search on {service_type}")
                pipeline = [
                    { "$match": filter_clause },
                    { "$limit": 10 },
                    { "$project": {"_id": 0, "embeddings": 0} }
                ]

            results = list(collection.aggregate(pipeline))
            print("results:", results)
            
            if not results:
                return json.dumps([{"message": "I found the associate, but no specific items match your criteria."}])
                
            return json.dumps(results)
            
        except Exception as e:
            return json.dumps([{"error": f"MongoDB search failed: {e}"}])