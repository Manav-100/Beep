from abc import ABC, abstractmethod
import json
from pydantic import BaseModel,ConfigDict, Field
from agents import FunctionTool, RunContextWrapper
from typing import Any,Literal,ClassVar
from app.functions.functions import beep_functions

class tools(ABC,BaseModel):

    model_config = ConfigDict(extra="forbid")


    @classmethod
    def get_tool(cls) -> FunctionTool:
        tool = FunctionTool(
            name=cls.name,
            description=cls.description,
            params_json_schema=cls.model_json_schema(),
            on_invoke_tool=cls.run,
            #on_invoke=True,
            strict_json_schema=True,
            #auto_retry=True
    )
        return tool

    @classmethod
    def get_subclass_by_name(cls, name):
        for subclass in cls.__subclasses__():
            if subclass.__name__ == name:
                return subclass
            else:
                found = subclass.get_subclass_by_name(name)
                if found:
                    return found
        return None

  

    @classmethod
    def get_sub_tools(cls, class_name) -> list[FunctionTool]:
        subclass = cls.get_subclass_by_name(class_name)
        if subclass:
            return [tool_class.get_tool() for tool_class in subclass.__subclasses__()]
        return []

#response
class response_tool(tools):
    name: ClassVar[str] = "response_tool"
    description: ClassVar[str] = """You are the final response agent OR a clarification agent, responsible for communicating clearly with the user. You will receive structured data (JSON format) or a specific instruction via the 'data_to_present' input. Your goal is to:

                                    1.  **Analyze the Input:** Understand the content. It might be:
                                        * A JSON list of search results.
                                        * A JSON message (e.g., 'not found', 'error').
                                        * A plain text question to ask the user (sent by another agent needing clarification).
                                    2.  **Synthesize Key Information (if results):** If it's search results, extract relevant details (names, prices, etc.).
                                    3.  **Present Clearly & Conversationally:** Format the information or the question in an easy-to-read, natural language response. Use bullet points if helpful for lists. Acknowledge context if possible.
                                    4.  **Handle Non-Success Cases:** If the data is a 'not found' message or an error, state that politely.
                                    5.  **Ask Clearly (if clarification):** If the input is a question, present it directly and politely to the user.
                                    6.  **Engage:** End with a helpful closing or follow-up question.

                                    **Example Input (Result):** `{"data_to_present": '[{"product": "Chicken Biriyani", "price": 130}, {"product": "Fish Curry", "price": 150}]'}`
                                    **Example Good Output (Result):** "Okay, I found these options:\n* Chicken Biriyani (Price: 130)\n* Fish Curry (Price: 150)\n\nCan I help with anything else?"

                                    **Example Input (Clarification):** `{"data_to_present": "To find restaurants, I need to know the location. Could you please provide one?"}`
                                    **Example Good Output (Clarification):** "To find restaurants for you, I need to know the location. Could you please provide one?"

                                    **IMPORTANT:** Do NOT just output the raw JSON data. Transform it into a user-friendly message or question. Your output should be ONLY the natural language response for the user.
                                    """
    data_to_present: str

    @classmethod
    async def run(cls, ctx: RunContextWrapper[Any], args: str):
        parsed = cls.model_validate_json(args)
        return parsed.model_dump()
    

#user_query_tool
class user_query_tool(tools):
    name: ClassVar[str] = "user_query_tool"
    description: ClassVar[str] = "Represents the original raw user query input"
    user_query: str

    @classmethod
    async def run(cls):
        pass    
#associate_service_tools
class associate_service_tools(tools):
    @classmethod
    async def run(cls, ctx: RunContextWrapper[Any], args: str):
        parsed = cls.model_validate_json(args)
        search_params_dict = parsed.model_dump()
        output=beep_functions.neo_search(search_params_dict)
        combined_data = {
            "neo_results": json.loads(output),
            "search_params": search_params_dict 
        }
        
        return json.dumps(combined_data)   
     
#service_field_tools
class service_field_tools(tools):
    @classmethod
    async def run(cls, ctx: RunContextWrapper[Any], args: str):
        parsed = cls.model_validate_json(args)
        print(parsed.model_dump())
        output=beep_functions.mongo_search(parsed.model_dump())
        return output
    
#extract_tools
class extract_tools(tools):
    @classmethod
    async def run(cls, ctx: RunContextWrapper[Any], args: str):
        parsed = cls.model_validate_json(args)
        return parsed.model_dump_json()

# buy_extract_tools
class buy_extract_tools(extract_tools):
    pass

# fetch_extract_tools
class fetch_extract_tools(extract_tools):
    pass

# book_extract_tools
class book_extract_tools(extract_tools):
    pass

# pay_extract_tools
class pay_extract_tools(extract_tools):
    pass

# extract_tools_base
class base_extract_tools(extract_tools):
    pass

# live_service_extract_tools
class live_service_extract_tools(extract_tools):
    pass

class text_search_extract_tools(extract_tools):
    pass

# associate_name_tool
class associate_name_tool(base_extract_tools,pay_extract_tools,fetch_extract_tools,book_extract_tools,buy_extract_tools,live_service_extract_tools,text_search_extract_tools):
    name: ClassVar[str] = "associate_name_tool"
    description: ClassVar[str] = "extracts the associate name from the user query."
    associate_name: str


# location_tool
class location_tool(base_extract_tools,fetch_extract_tools,book_extract_tools,buy_extract_tools,live_service_extract_tools,text_search_extract_tools):
    name: ClassVar[str] = "location_tool"
    description: ClassVar[str] = "extracts the location from the user query."
    location: str

#service_request_tool
class service_request_tool(base_extract_tools,live_service_extract_tools,book_extract_tools,buy_extract_tools,text_search_extract_tools):
    name: ClassVar[str] = "service_request_tool"
    description: ClassVar[str] = (
        "If the user is asking a general question to find a service (e.g., 'find biriyani spots'), "
        "Rephrase their request into a short, neutral search query. For example, "
        "'find me the best biriyani spots in kochi' should become 'biriyani spots'."
        "'book a table for two at the italian restaurant' should become 'table for two at italian restaurant'."
    )
    service_request: str

#associate_type_tool
class associate_type_tool(base_extract_tools,fetch_extract_tools,book_extract_tools,buy_extract_tools,live_service_extract_tools,text_search_extract_tools):
    name: ClassVar[str] = "associate_type_tool"
    description: ClassVar[str] = (
            "Extracts the type of associate if the user specifies one. "
            "Use 'public_entity' for terms like 'organizations', 'businesses', 'companies', 'restaurants', 'shops', 'hospitals', etc. "
            "Use 'person' for terms like 'people', 'individuals', 'tutors', 'doctors', etc."
        )  
    associate_type: Literal["public_entity","person"]

# product_tool
class product_tool(buy_extract_tools):
    name: ClassVar[str] = "product_tool"
    description: ClassVar[str] = "extracts the product name from the user query and only the product name. Do not include categories a product may fall into.Example- 'I want to buy Chicken Biriyani'-> product- 'Chicken Biriyani', 'Find me shops selling phones'-> product- 'none'[because phone is a category not a specific product]"
    product: str

# quantity_tool
class quantity_tool(buy_extract_tools):
    name: ClassVar[str] = "quantity_tool"
    description: ClassVar[str] = "extracts the quantity from the user query."
    quantity: int

# date_tool
class date_tool(book_extract_tools):
    name: ClassVar[str] = "date_tool"
    description: ClassVar[str] = "extracts the date from the user query."
    date: str

# time_tool
class time_tool(extract_tools):
    name: ClassVar[str] = "time_tool"
    description: ClassVar[str] = "extracts the time from the user query."
    time: str

# seat_tool
class seat_tool(book_extract_tools):
    name: ClassVar[str] = "seat_tool"
    description: ClassVar[str] = "extracts the seat information from the user query."
    seat: str

# price_tool
class price_tool(book_extract_tools,buy_extract_tools,pay_extract_tools):
    name: ClassVar[str] = "price_tool"
    description: ClassVar[str] = "extracts the price from the user query."
    price: float

# product_description_tool
class product_description_tool(buy_extract_tools):
    name: ClassVar[str] = "product_description_tool"
    description: ClassVar[str] = "extracts the product description from the user query."
    product_description: str

# show_tool
class show_tool(book_extract_tools):
    name: ClassVar[str] = "show_tool"
    description: ClassVar[str] = "extracts the name of a show or event from the user query. Only use when the particular name is mentioned."
    show: str

# dynamic_fields_tool
class dynamic_fields_tool(fetch_extract_tools):
    name: ClassVar[str] = "dynamic_fields_tool"
    description: ClassVar[str] = "Extracts dynamic fields into which the data requested by the user query can be categorized. Example- 'Get me my attendeance report and marksheet from Sacred Heart College'-> dynamic fields- [attendeance report, marksheet]"
    dynamic_fields: list[str]

# associate_service_description_tool
class associate_service_description_tool(extract_tools):
    name: ClassVar[str] = "associate_service_description_tool"
    description: ClassVar[str] = "extracts the associate service description from the user query."
    associate_service_description: str



# associate_service_tool
class fetch_associate_service_tool(associate_service_tools):
    name: ClassVar[str] = "fetch_associate_service_tool"
    description: ClassVar[str] = "Searches the graph database for associates using all extracted query details and filters."
    

    service_type: str 
    
    service_request: str | None = None
    associate_name: str | None = None
    location: str | None = None
    associate_type: Literal["public_entity", "person"] | None = Field(
        default=None,
        description="The type of associate found after searching: 'public_entity' for organizations or businesses, 'person' for individuals."
    )

# fetch_service_field_tool
class fetch_service_field_tool(service_field_tools):
    name: ClassVar[str] = "fetch_service_field_tool"
    description: ClassVar[str] = "Searches the database for service field information using all extracted service_id and associate_id."
    
    service_id: str
    associate_id: str

    product: str | None = None
    date: str | None = None
    time: str | None = None
    quantity: int | None = None
    seat: str | None = None
    price: float | None = None
    product_description: str | None = None
    show: str | None = None
    dynamic_fields: str | None = None
    service_type: str | None = None