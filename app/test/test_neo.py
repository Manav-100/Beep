import os
import uuid
from neo4j import GraphDatabase
from app.database.database import create_field_templates,create_location_hierarchy,create_service_templates,create_vector_index
from app.registration.registration import registration
from dotenv import load_dotenv

load_dotenv()
NEO4J_URL=os.getenv("NEO4J_URL")
NEO4J_USER=os.getenv("NEO4J_USER")
NEO4J_PASSWORD=os.getenv("NEO4J_PASSWORD")

driver = GraphDatabase.driver(NEO4J_URL, auth=(NEO4J_USER, NEO4J_PASSWORD))

#create location, service_template and field_template nodes
"""if __name__ == "__main__":
    with driver.session() as session:
        session.execute_write(create_vector_index)
        session.execute_write(create_service_templates)
        session.execute_write(create_field_templates)
        session.execute_write(create_location_hierarchy)
    driver.close()
    print("✅  Service templates, field templates, and locations created.")
"""

if __name__ == "__main__":

    associate_data = [
        {
            "name": "mariyas curry house",
            "associate_id": str(uuid.uuid4()),
            "associate_description": "A traditional Kerala restaurant offering a variety of authentic dishes We also provide catering services for events with a focus on Kerala cuisine, Chinese and Arabic dishes.",
            "image": "https://example.com/mariyas_curry_house.jpg",
            "type": "public_entity",
            "location": "Kochi",
            "services": [
                {
                    "associate_service_description": "Kerala and Chinese Cuisine",
                    "service_type": "buy",
                    "field_instances": [
                        {
                            "product": "chicken biriyani",
                            "price": 130,
                            "product_service_description": "Aromatic chicken biriyani with spices and herbs."
                        },
                        {
                            "product": "fish curry",
                            "price": 150,
                            "product_service_description": "Spicy fish curry made with fresh catch from the Arabian Sea."
                        },
                        {
                            "product": "chicken curry",
                            "price": 120,
                            "product_service_description": "Traditional chicken curry with a blend of Kerala spices."
                        },
                        {
                            "product": "parotta",
                            "price": 10,
                            "product_service_description": "Soft and flaky parotta, a popular Kerala bread."
                        },
                        {
                            "product": "kappa",
                            "price": 60,
                            "product_service_description": "Homegrown kappa (tapioca) served with spicy fish curry."
                        },
                        {
                            "product": "prawns fry",
                            "price": 200,
                            "product_service_description": "Crispy prawns fry, a seafood delicacy."
                        }
                    ]
                },
                {
                    "associate_service_description": "veg and non-veg catering",
                    "service_type": "live_service",
                    "field_instances": [
                        {   
                            "product_service_description": "traditional kerala sadya with a variety of vegetarian dishes, served on banana leaves.",
                            "date": "2023-10-01",
                            "time": "10:00",
                            "price": 1000
                        },
                        {   
                            "product_service_description": "traditional kerala sadya with a variety of vegetarian dishes, served on banana leaves.",
                            "date": "2023-10-01",
                            "time": "12:00",
                            "price": 1000
                        },
                        {
                            "product_service_description": "traditional kerala sadya with a variety of vegetarian dishes, served on banana leaves.",
                            "date": "2023-10-01",
                            "time": "14:00",
                            "price": 1000
                        },
                        {
                            "product_service_description": "traditional kerala sadya with a variety of vegetarian dishes, served on banana leaves.",
                            "date": "2023-10-02",
                            "time": "10:00",
                            "price": 1500
                        },
                        {
                            "product_service_description": "traditional kerala sadya with a variety of vegetarian dishes, served on banana leaves.",
                            "date": "2023-10-02",
                            "time": "12:00",
                            "price": 1500
                        },
                        {
                            "product_service_description": "traditional kerala sadya with a variety of vegetarian dishes, served on banana leaves.",
                            "date": "2023-10-02",
                            "time": "14:00",
                            "price": 1500
                        }
                    ]
                },
                {
                    "associate_service_description": "assosciation data",
                    "service_type": "fetch",
                    "field_instances": [
                        {
                            "dynamic_fields": "data"
                        }
                    ]
                },
                {
                    "associate_service_description": "general search",
                    "service_type": "text_search",
                    "field_instances": [
                        {
                            "active":True
                        }
                    ]
                }
            ]
        },
        {
            "name": "shenoys theatre",
            "associate_id": str(uuid.uuid4()),
            "associate_description": "Shenoys is a popular theatre in Kochi showcasing the latest Malayalam and international movies with comfortable seating and modern amenities.",
            "image": "https://example.com/shenoys_theatre.jpg",
            "type": "public_entity",
            "location": "Kochi",
            "services": [
                {
                    "associate_service_description": "movie shows",
                    "service_type": "book",
                    "field_instances": [
                        {
                            "show": "Manjummel Boys",
                            "price": 150,
                            "product_service_description": "A thrilling Malayalam adventure drama.",
                            "seats": [
                                "A1, A2, A3"
                            ]
                        },
                        {
                            "show": "Premalu",
                            "price": 120,
                            "product_service_description": "A romantic comedy blockbuster.",
                            "seats": [
                                "B1, B2, B3"
                            ]
                        }
                    ]
                },
                {
                    "associate_service_description": "general search",
                    "service_type": "text_search",
                    "field_instances": [
                        {
                            "active":True
                        }
                    ]
                }
            ]
        }
    ]

    new_associates = [
        # --- Restaurant 2 (Different Location) ---
        {
            "name": "Paragon Restaurant",
            "associate_id": str(uuid.uuid4()),
            "associate_description": "Famous Malabar restaurant known for biriyani and seafood.",
            "image": "https://example.com/paragon.jpg",
            "type": "public_entity",
            "location": "Aluva", # Different location from Mariyas
            "services": [
                {
                    "associate_service_description": "Malabar Cuisine Takeaway & Dine-in",
                    "service_type": "buy",
                    "field_instances": [
                        { "product": "Chicken Biriyani", "price": 160, "product_service_description": "Signature Kozhikode style chicken biriyani." },
                        { "product": "Mutton Biriyani", "price": 180, "product_service_description": "Rich Malabar mutton biriyani." },
                        { "product": "Fish Mango Curry", "price": 220, "product_service_description": "Tangy curry with fresh fish and raw mango." },
                        { "product": "Appam", "price": 15, "product_service_description": "Soft rice flour pancakes." }
                    ]
                },
                {
                    "associate_service_description": "Table Reservations",
                    "service_type": "book",
                    "field_instances": [
                        # Represent available slots/tables
                        { "date": "2025-10-20", "time": "19:00", "seat": "Table for 4", "product_service_description": "Dinner table reservation for 4 people."},
                        { "date": "2025-10-20", "time": "20:00", "seat": "Table for 2", "product_service_description": "Dinner table reservation for 2 people."},
                        { "date": "2025-10-21", "time": "13:00", "seat": "Table for 6", "product_service_description": "Lunch table reservation for 6 people."}
                    ]
                },
                {
                    "associate_service_description": "general search info",
                    "service_type": "text_search",
                    "field_instances": [{"active": True}] # Placeholder
                }
            ]
        },
        # --- Hospital (Book, Fetch, Pay) ---
        {
            "name": "Lakeshore Hospital",
            "associate_id": str(uuid.uuid4()),
            "associate_description": "Multi-speciality hospital in Kochi providing advanced healthcare services.",
            "image": "https://example.com/lakeshore.jpg",
            "type": "public_entity",
            "location": "Kochi",
            "services": [
                {
                    "associate_service_description": "Doctor Appointments",
                    "service_type": "book",
                    "field_instances": [
                        { "product": "Cardiology Consultation", "date": "2025-10-21", "time": "10:00", "product_service_description": "Appointment with Dr. Anil Kumar, Cardiologist."},
                        { "product": "General Checkup", "date": "2025-10-22", "time": "11:30", "product_service_description": "Routine health checkup slot."},
                        { "product": "Pediatrics Appointment", "date": "2025-10-21", "time": "14:00", "product_service_description": "Appointment with Dr. Susan Mathew, Pediatrician."}
                    ]
                },
                {
                    "associate_service_description": "Patient Records Access",
                    "service_type": "fetch",
                    "field_instances": [
                        # This 'dynamic_fields' value is just a placeholder.
                        # The actual data file path/reference would be used in a real scenario.
                        { "dynamic_fields": "path/to/patient/records_schema.json" }
                    ]
                },
                {
                    "associate_service_description": "Bill Payment Portal",
                    "service_type": "pay",
                    "field_instances": [
                        # Often payment services don't list specific items this way,
                        # but might have fields for invoice numbers etc. Placeholder here.
                        { "product_service_description": "Online payment for hospital bills.", "price": 0.0 }
                    ]
                },
                 {
                    "associate_service_description": "general search info",
                    "service_type": "text_search",
                    "field_instances": [{"active": True}] # Placeholder
                }
            ]
        },
        # --- Taxi Service (Live Service) ---
        {
            "name": "Kochi Taxi Cooperative",
            "associate_id": str(uuid.uuid4()),
            "associate_description": "Reliable and affordable taxi services across Kochi and surrounding areas.",
            "image": "https://example.com/kochitaxi.jpg",
            "type": "public_entity",
            "location": "Kochi", # Service operates *in* Kochi
            "services": [
                {
                    "associate_service_description": "City Taxi Booking",
                    "service_type": "live_service",
                    "field_instances": [
                        # Live services might not list specific 'products' but service types/slots
                        { "product_service_description": "Standard sedan taxi for city travel.", "price": 15.00, "time": "Any", "date": "Today"}, # Price per km maybe?
                        { "product_service_description": "SUV taxi for airport transfer.", "price": 800.00, "time": "Any", "date": "Today"}, # Fixed price example
                        { "product_service_description": "Hourly rental taxi.", "price": 300.00, "time": "Any", "date": "Today"} # Price per hour
                    ]
                },
                 {
                    "associate_service_description": "general search info",
                    "service_type": "text_search",
                    "field_instances": [{"active": True}] # Placeholder
                }
            ]
        },
         # --- College (Fetch, Text Search) ---
        {
            "name": "Sacred Heart College",
            "associate_id": str(uuid.uuid4()),
            "associate_description": "Autonomous college in Thevara, Kochi, offering various undergraduate and postgraduate programs.",
            "image": "https://example.com/shcollege.jpg",
            "type": "public_entity",
            "location": "Kochi",
            "services": [
                {
                    "associate_service_description": "Student Academic Records",
                    "service_type": "fetch",
                    "field_instances": [
                        { "dynamic_fields": "path/to/student/records_schema.json" }
                    ]
                },
                 {
                    "associate_service_description": "general search info about courses and admissions",
                    "service_type": "text_search",
                    "field_instances": [{"active": True}] # Placeholder for text search content
                }
            ]
        },
        # --- Individual Tutor (Person, Live Service) ---
         {
            "name": "Anitha Rajan",
            "associate_id": str(uuid.uuid4()),
            "associate_description": "Experienced Maths tutor offering personalized sessions for students from Class 8 to 12.",
            "image": "https://example.com/anitha_tutor.jpg",
            "type": "person", # Test the type filter
            "location": "Kochi",
            "services": [
                {
                    "associate_service_description": "Maths Tutoring Sessions",
                    "service_type": "live_service",
                    "field_instances": [
                        { "product_service_description": "One-hour online maths session - Class 10", "price": 500.00, "time": "17:00", "date": "Weekdays"},
                        { "product_service_description": "One-hour in-person maths session - Class 12", "price": 700.00, "time": "18:00", "date": "Weekdays"}
                    ]
                },
                 {
                    "associate_service_description": "general search info",
                    "service_type": "text_search",
                    "field_instances": [{"active": True}] # Placeholder
                }
            ]
        }
    ]
    full_associates_list = associate_data + new_associates
    for data in full_associates_list:
        reg=registration(data)
        with driver.session() as session:
            session.execute_write(
                reg.register_associate)

        print(f"✅ Associate '{data['name']}' registered successfully!")
        
        try:
            reg.register_associate_data()
            print(f"✅ Associate '{data['name']}' data saved to database successfully!")
        except Exception as e:
            print(f"❌ Error saving data for associate '{data['name']}': {e}")
