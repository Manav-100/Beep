from app.tool_manager.base import base
from app.functions.functions import neo_search_functions

# app/tool_manager/tools/neo_search.py
from app.tool_manager.base import base
from neo4j import GraphDatabase

class neo_search_simple(base):
    @property
    def name(self):
        return "neo_search_simple"

    @property
    def description(self):
        return (
            """All requests go through the neo search tool first to find the relevant associate and its services.
             \n\nExample 1:\nUser: 'Find me theaters in New York'\nOutput: associate_service_description='theater showing movie,play,music shows,live events', location='New York',target_tool='book'\n\nExample 2:\nUser: 'Show me available car rentals in Los Angeles'\nOutput: target_tool='book',associate_service_description='cars for rent', location='Los Angeles'\n\nExample 3:\nUser: 'Buy me Coca-Cola from the beverage shop'\nOutput: product='Coca-Cola',associate_service_description='sale of beverages,drinks' associate_name='beverage_shop',target_tool='book'\n\nExample 4:\nUser: 'What concerts are available at Madison Square Garden?'\nOutput: associate_name='Madison Square Garden', target_tool='book',associate_service_description='concerts,live events availabel for booking', location='Madison Square Garden.\n\nExample 5:\nUser: 'Find me a pizza place in Chicago'\nOutput: associate_service_description='pizza restaurant', location='Chicago',product="pizza", target_tool='buy'"""

            
        )

    @property
    def field_templates_to_use(self):
        return [
            "associate_name",
            "associate_type",
            "associate_service_description",
            "location",
            "quantity",
            "product",
            "dynamic_fields",
            "seat",
            "price",
            "date",
            "time",
            "product_service_description",
            "show",
            "target_tool",
            "text_search_content"
        ]


    @property
    def field_templates_required(self):
        return ["target_tool","associate_service_description"]
    

    
   

    def run(self, **kwargs):
        neo_search=neo_search_functions()
        neo_search.neo_search_simple(**kwargs)
        return neo_search.run()
    

