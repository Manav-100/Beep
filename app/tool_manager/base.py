from abc import ABC, abstractmethod
from typing import List, Dict, Any, Union



class base(ABC):
    
    field_templates = ["product", "date", "time", "quantity", "seat", "price", "product/service_description", "live_service", "show", "dynamic_fields","live_service"]
    graph_nodes=["assosciate_name","location","service_template","field_template","service_instance"]
    tool_parameters_only=["search_condition","text_search_content","message_content","confirmation"]
    base_tools=["buy","book","live_service","fetch","pay"]

    tool_parameters: Dict[str, Dict[str, Any]] = {

        
        "target_tool": {
            "type": "string",
            "description": """One of: 
                - buy: product search or shopping
                - book: reservations or scheduling
                - live_service: hiring professionals for real-world tasks
                - fetch: personal/private user data
                - pay: financial transactions
                - text_search: general/public information"""

        },
        

        "associate_name": {
            "type": "string",
            "description": "Name of the associate to execute the service from. To be used only when the name is specified or the user is reffering to an associate by their name "
        },
        "associate_type": {
            "type": "string",
            "enum": ["person", "public_entity"],
            "description": "Type of the associate, either a person or a public entity"
        },
        "product": {
            "type": "string",
            "description": "The specific, concrete name of ONE product, dish, or item the user is asking about. \
                        Examples: 'Chicken Biriyani', 'MacBook Pro', 'iPhone 15','ScrewDriver'. \
                        Do not put service categories here — those belong in 'service_instance'."
        },
        "location": {
            "type": "string",
            "description": "Location where the service is to be provided or where the product is available"
        },
        "date": {
            "type": "string",
            "format": "date", 
            "description": "Date for the service or product availability, in YYYY-MM-DD format"
        },
        "time": {
            "type": "string",
            "format": "time", 
            "description": "Time for the service or product availability, in HH:MM format"
        },
        "quantity": {
            "type": "integer", 
            "description": "Quantity of the product or service required"
        },
        "seat": {
            "type": "integer", 
            "description": "name of seat for some service requested by the user, if applicable"
        },
        "price": {
            "type": "number", 
            "description": "Price of the product or service, if applicable"
        },
        "product_service_description": { 
            "type": "string",
            "description": "description or mention of features of a service or product, not the same as just stating or naming the product or service"
        },
        "live_service": {
            "type": "string",
            "description": "Name of the live service to be booked, if applicable"
        },
        "show": {
            "type": "string",
            "description": "Name of the show or event to be booked, if applicable"
        },
        "confirmation": {
            "type": "boolean",
            "description": "Ask the user for confirmation before proceeding with executing the service or cancelling it"
        },
        "message_content": {
            "type": "string",
            "description": "Content of the message or complaint a user wants to send to the associate"
        },
        "dynamic_fields":{
            "type":"array",
            "items": { "type": "string" },
            "description":"list of dynamic category names under which the data that a user wants to fetch data from falls under"
        },
        "text_search_content":{
            "type":"string",
            "description":"The text data a user entered to do a semantic search for on the enitre "
        },
        "live_service":{
            "type":"string",
            "description":"Name of the live service which is to be booked in real life"
        },
        "search_condition":{
            "type":"string",
            "description":"The search condition in natural language that the user wants to search for user for complex queries"
        },
        "associate_service_description":{
            "type":"string",
            "description":"A short, general description of a service a business/associate offers, not a specific product or brand. \
                The description is predicted from the user query  using details about their service request or product description to search among in the network among the associates in their description of their services \
                Examples: 'vegetarian and non vegetarian chinese food', 'laptop and phone repair', '24/7 taxi service', 'luxury hotel rooms'. \
                NEVER put specific dish names, product names, brand names, or one-off items here — those belong in 'product'. \
                If the user only mentions a specific product, leave this blank."

        }

    }



    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        pass
    
    @property
    @abstractmethod
    def field_templates_to_use(self) -> List[str]:
        pass
    
    @property
    @abstractmethod
    def field_templates_required(self) -> List[str]:
        pass

   



    @abstractmethod
    def run(self, **kwargs):
        pass

    

    def json_schema(self) -> dict[str, Any]:

        properties_schema = {
        name: self.tool_parameters[name] for name in self.field_templates_to_use 
        }


        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": {
                    "type": "object",
                    "properties": properties_schema,
                    "required":self.field_templates_required,
                    "additionalProperties":False

                },
            "strict":False
                
            }
        }

