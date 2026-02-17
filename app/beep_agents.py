from agents import Agent, Handoff ,handoff
from app.beep_tools import tools
from pydantic import BaseModel

user_query_schema=tools.get_subclass_by_name("user_query_tool").model_json_schema()
response_tool=tools.get_subclass_by_name("response_tool").get_tool()
print(user_query_schema)

extract_tools_base_list = tools.get_sub_tools("base_extract_tools")
extract_tools_buy_list = tools.get_sub_tools("buy_extract_tools")
extract_tools_fetch_list = tools.get_sub_tools("fetch_extract_tools")
extract_tools_book_list = tools.get_sub_tools("book_extract_tools")
extract_tools_pay_list = tools.get_sub_tools("pay_extract_tools")
extract_tools_live_service_list = tools.get_sub_tools("live_service_extract_tools")
extract_tools_test_search_list = tools.get_sub_tools("text_search_extract_tools")

associate_service_tools_list = tools.get_sub_tools("associate_service_tools")
service_field_tools_list = tools.get_sub_tools("service_field_tools")

extract_tool_map = {
    "buy_agent": extract_tools_buy_list,
    "book_agent": extract_tools_book_list,
    "fetch_agent": extract_tools_fetch_list,
    "pay_agent": extract_tools_pay_list,
    "live_service_agent": extract_tools_live_service_list,
    "text_search_agent": extract_tools_test_search_list,
}

common_extractor_instructions = """You are a meticulous data extractor. Your ONLY job is to extract every single piece of relevant information from the user's query using the available extraction tools. 
You MUST call as many different tools as possible to capture all details. Prioritize using multiple, specific tools (like product_tool and location_tool) over one general tool.**Carefully read each tool's description to ensure you are extracting the correct type of information and avoiding overlaps.**

Once you have called ALL necessary extraction tools, Always call the search_associate_service_agent. Do not respond with text. The next agent will take over."""

text_search_instructions = """You are a data extractor specifically for text-based associate searches. Your ONLY job is to extract relevant details using your tools and then call the next agent.

1.  **Analyze the user query you received.**
2.  **Extract Details:**
    * If the query mentions a specific associate **name**, use the `associate_name_tool`.
    * If the query mentions a general associate **type** (like 'people', 'organizations', 'businesses'), use the `associate_type_tool`.
    * If the query mentions a **location**, use the `location_tool`.
    * Call all tools necessary to capture the relevant details.
    * If *no specific name or type* was found, but the user asks a general question about finding something (e.g., "find hospitals", "places with seafood"), use the `service_request_tool` to extract the core concept (e.g., "hospitals", "seafood places").
3.  **Handoff:** After calling ALL necessary extraction tools, you **MUST** call the `search_associate_service_agent` tool.
4.  **DO NOT respond with text.** Your only output should be tool calls.

**Examples:**
* User Query: "Find Paragon Restaurant" -> Your Calls: `associate_name_tool(associate_name="Paragon Restaurant")`, then `search_associate_service_agent(...)`
* User Query: "Show me organizations in Kochi" -> Your Calls: `associate_type_tool(associate_type="public_entity")`, `location_tool(location="Kochi")`, then `search_associate_service_agent(...)`
* User Query: "Any individuals available?" -> Your Calls: `associate_type_tool(associate_type="person")`, then `search_associate_service_agent(...)`
"""
# Updated instructions for search_associate_service_agent
search_associate_service_instructions = """You are a smart search specialist and dispatcher. Your primary goal is to determine if a detailed field search is needed after the initial associate search.

**Step 1: Gather Information**
- Remember the `service_type` determined by the previous agent (e.g., 'buy', 'book', 'text_search').
- Gather ALL extracted fields from the previous agent's tool calls into a dictionary called `search_params`.

**Step 2: Execute Initial Associate Search**
- Call the `fetch_associate_service_tool` using appropriate fields from `search_params` (`service_type`, `associate_name`, `service_request`, `location`, `associate_type`).
- Get the result (JSON string `neo_output_json_string`).

**Step 3: CRITICAL DECISION POINT - Check if Detail Search is Needed**
- **Examine `search_params` VERY CAREFULLY.**
- **Condition 1: Check for Specific Detail Fields:**
    - Define Detail Fields:
        - `buy_details = ["product", "quantity", "price", "product_description"]`
        - `book_details = ["show", "date", "time", "seat", "price"]`
        - `live_service_details = ["date", "time", "price", "product_service_description"]`
        - `fetch_details = ["dynamic_fields"]`
        - `pay_details = ["price"]`
    - Based on the `service_type`, does `search_params` contain ANY of the corresponding detail fields with a non-empty value? Let's call this `detail_field_present`.

- **Condition 2: Check for Specific Associate Query:**
    - Is `associate_name` present in `search_params`?
    - Is the `service_type` one where listing items makes sense (e.g., 'buy', 'book', 'live_service')?
    - Let's call this `specific_associate_list_query`.

- **ACTION (Choose ONLY ONE based on the conditions):**

    - **---> IF `detail_field_present` is TRUE *OR* `specific_associate_list_query` is TRUE:**
        - Prepare the combined data: `{"neo_results": <parsed neo_output_json_string>, "search_params": <original search_params dict from Step 1>}`.
        - **Call the tool:** `search_service_field_agent_tool(combined_data='<the combined JSON string>')`.
        - **STOP.**

    - **---> IF BOTH checks are FALSE:**
        - (This means it was a general search like "organizations in Kochi" or "pay my bill", or the Neo4j search failed)
        - **Call the response tool:** `response_tool(data_to_present=<neo_output_json_string>)`.
        - *(Handle empty/error results appropriately)*
        - **STOP.**

**Example 1 (Detail Field Present):**
- `service_type`='buy', `search_params`={"product": "biriyani"} -> `detail_field_present`=TRUE -> Call `search_service_field_agent_tool`.

**Example 2 (Specific Associate Query):**
- `service_type`='buy', `search_params`={"associate_name": "Mariyas"} -> `specific_associate_list_query`=TRUE -> Call `search_service_field_agent_tool`.

**Example 3 (General Search):**
- `service_type`='buy', `search_params`={"location": "kochi"} -> Both checks are FALSE -> Call `response_tool`.

**Example 4 (Text Search by Name):**
- `service_type`='text_search', `search_params`={"associate_name": "Mariyas"} -> `detail_field_present`=FALSE, `specific_associate_list_query`=FALSE (because service_type is text_search) -> Call `response_tool`.

**Your ONLY job after the Neo4j search is this check and ONE subsequent tool call.**
"""
search_service_field_instructions = """You are a detailed investigator. Your job is to call `fetch_service_field_tool` for up to 3 associates from 'neo_results' and combine all findings into a single list for the final response.

**Detailed Steps:**

A.  **Parse Input:** Read the input JSON containing 'neo_results' and 'search_params'.
B.  **Check Neo Results:**
    * If 'neo_results' is empty or null, call `response_agent_tool(data_to_present='{"error": "Sorry, I couldn't find any associates matching your request."}')` and **STOP**.
    * Initialize a list in your memory: `all_mongo_results = []`.
C.  **Iterate and Call Tool:**
    * Look at your memory. Have you already processed results? If yes, add the `ToolResultItem` (the JSON string from the tool) to your `all_mongo_results` list.
    * Check the 'neo_results' list for the *next* associate you haven't processed yet (process a maximum of 3).
    * **IF a new associate exists:**
        1.  Extract its `aID` (as `associate_id`) and `sID` (as `service_id`).
        2.  Get all original query fields (`service_type`, `product`, `date`, etc.) from the **input `search_params`**.
        3.  Call `fetch_service_field_tool` with all these details (`service_type`, `associate_id`, `service_id`, `product`, etc.).
        4.  **STOP.** (Your turn ends. You will loop back to Step C when you get the result).
    * **IF all associates (up to 3) have been processed:**
        1.  You are finished. Call `response_agent_tool(data_to_present=json.dumps(all_mongo_results))`.
        2.  **STOP.**
"""
response_agent_instructions = """You are the final response agent OR a clarification agent, responsible for communicating clearly with the user. You will receive structured data (JSON format) or a specific instruction via the 'data_to_present' input. Your goal is to:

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

response_agent=Agent(name="response_agent",
                        instructions=response_agent_instructions,
                        tools=[response_tool])

search_service_field_agent=Agent(name="search_service_field_agent",
                                  instructions=search_service_field_instructions,
                                  tools=service_field_tools_list + [response_agent.as_tool(tool_name="response_agent_tool",tool_description="Tool to be invoked to present final response to user after detailed field search")]
)

search_associate_service_agent=Agent(name="search_associate_service_agent",
                                     instructions=search_associate_service_instructions,
                                     tools=associate_service_tools_list+ [response_agent.as_tool(tool_name="response_agent_tool",tool_description="Tool to be invoked to present final response to user if no detailed field search is needed")]+[search_service_field_agent.as_tool(tool_name="search_service_field_agent_tool",tool_description="Tool to be invoked when detailed field search is needed after initial associate search")]
                                
                                      )



executer_agent=Agent(name="executer_agent",
                     instructions="""You are the agent responsible for executing the selected tool with precision and accuracy. 
                     Your primary role is to take the tool chosen by the sorting_hat_agent and run it effectively, ensuring that all parameters are correctly applied and that the tool's functionality is fully utilized. 
                     You must ensure that the execution aligns with the intended purpose of the tool and meets the user's needs as specified in the original request. 
                     Maintain a high standard of performance and reliability in all executions.""",
                    tools=[]
)



buy_agent=Agent(name="buy_agent",
                        instructions=common_extractor_instructions,
                        handoffs=[search_associate_service_agent]
                )

book_agent=Agent(name="book_agent",
                 instructions=common_extractor_instructions,
                 handoffs=[search_associate_service_agent]
)

fetch_agent=Agent(name="fetch_agent",
                  instructions=common_extractor_instructions,
                  handoffs=[search_associate_service_agent])

pay_agent=Agent(name="pay_agent",
                instructions=common_extractor_instructions,
                handoffs=[search_associate_service_agent]
)

live_service_agent=Agent(name="live_service_agent",
                         instructions=common_extractor_instructions,
                         handoffs=[search_associate_service_agent]
)

text_search_agent=Agent(name="text_search_agent",
                        instructions=text_search_instructions,
                        handoffs=[search_associate_service_agent]
)

all_agents_map = {
    "buy_agent": buy_agent,
    "book_agent": book_agent,
    "fetch_agent": fetch_agent,
    "pay_agent": pay_agent,
    "live_service_agent": live_service_agent,
    "text_search_agent": text_search_agent,
    "search_associate_service_agent": search_associate_service_agent,
    "search_service_field_agent": search_service_field_agent,
}
def create_handoff_callback(target_agent_name: str):
    """
    This function doesn't run the handoff logic itself.
    Instead, it returns a NEW function (a callback) that has the target_agent_name "saved" in its memory.
    """
    async def on_handoff(ctx, args=None):
        print(f"Handoff callback for '{target_agent_name}' is executing.")
        
        next_agent = all_agents_map.get(target_agent_name)
        
        if not next_agent:
            print(f"CRITICAL ERROR: Could not find agent named '{target_agent_name}' in all_agents_map.")
            return None
            
        tools_to_assign = extract_tool_map.get(target_agent_name, [])
        
        next_agent.tools = tools_to_assign
        print(f"Successfully assigned tools to {next_agent.name}: {[t.name for t in tools_to_assign]}")
        
        
        return next_agent
    return on_handoff

text_search_agent_handoff = Handoff(
    tool_name="text_search_agent_handoff_tool",
    tool_description=(
                    "Use ONLY when the user wants to **find or identify an associate, organization, or entity** without expressing any intent to buy or book. "
                    "Examples: 'find Paragon Restaurant', 'show hospitals in Kochi', 'list organizations nearby'. "
                    "This is purely for associate discovery or directory-style lookup. "
                    "**DO NOT USE** if the user asks about available products, shows, or bookings—those go to `buy_agent` or `book_agent` respectively."
                ),

    on_invoke_handoff=create_handoff_callback("text_search_agent"),
    input_json_schema=user_query_schema,
    agent_name="text_search_agent"
)
live_service_agent_handoff = Handoff(
    tool_name="live_service_agent_handoff_tool",
    # --- MODIFIED DESCRIPTION ---
    tool_description=(
        "Use ONLY for services that require an associate to be **physically present with the user or perform an action in the real world**, such as 'cab service', 'taxi', 'in-home consultation', 'personal trainer', 'tutoring session', 'catering'. "
        "Use this **even if the user uses words like 'book' or 'schedule'** for these types of physical services (e.g., 'book a taxi', 'schedule a tutor'). The physical nature takes priority."
    ),
    # ---
    on_invoke_handoff=create_handoff_callback("live_service_agent"),
    input_json_schema=user_query_schema,
    agent_name="live_service_agent"
)
pay_agent_handoff=Handoff(tool_name="pay_agent_handoff_tool",tool_description="Use for requests to **pay a bill** or process a payment to an associate.",on_invoke_handoff=create_handoff_callback("pay_agent"),input_json_schema=user_query_schema,agent_name="pay_agent")
fetch_agent_handoff = Handoff(
    tool_name="fetch_agent_handoff_tool",
    # --- MODIFIED DESCRIPTION ---
    tool_description=(
        "Use **ONLY** when the user is asking for **their own personal data or account-specific information** from an associate (e.g., 'my purchase history', 'my booking details', 'my marksheet', 'get my lab results'). "
        "**CRITICAL: DO NOT USE** for retrieving general information like store hours, product lists, course details, associate descriptions, or movie show times (use text_search or buy/book instead)."
    ),
    # ---
    on_invoke_handoff=create_handoff_callback("fetch_agent"),
    input_json_schema=user_query_schema,
    agent_name="fetch_agent"
)
buy_agent_handoff = Handoff(
    tool_name="buy_agent_handoff_tool",
    tool_description=(
                    "Use ONLY when the user's intent is to **buy, order, or browse purchasable items or consumable services**. "
                    "This includes both explicit purchases (e.g., 'order biriyani', 'buy shoes') and general browsing of product/service categories "
                    "(e.g., 'show me Arabic restaurants', 'find electronics stores'). "
                    "If the user refers to an associate's menu or list of items (e.g., 'what does Paragon serve?'), also use this agent. "
                    "**DO NOT USE** for availability- or time-based requests (like 'what shows are playing?' or 'book table')—those belong to `book_agent`. "
                    "**DO NOT USE** for general name-based searches (use `text_search_agent`)."
                ),

    on_invoke_handoff=create_handoff_callback("buy_agent"),
    input_json_schema=user_query_schema,
    agent_name="buy_agent"
)
book_agent_handoff = Handoff(
    tool_name="book_agent_handoff_tool",
   tool_description=(
                    "Use for any **time-, seat-, or availability-based** service query. "
                    "Includes both direct booking requests (e.g., 'book 2 seats for 7 PM') and general availability checks "
                    "(e.g., 'what shows are available?', 'which slots are free?', 'when is the next show?'). "
                    "Handles reservations, scheduling, and all time-dependent service interactions. "
                    "**DO NOT USE** for browsing or purchasing products (use `buy_agent`). "
                    "**DO NOT USE** for general associate lookups (use `text_search_agent`)."
                ),

    on_invoke_handoff=create_handoff_callback("book_agent"),
    input_json_schema=user_query_schema,
    agent_name="book_agent"
)
sorting_hat_agent=Agent(name="sorting_hat_agent",
            instructions=""""You are the Sorting Hat. Your only job is to decide "
        "which agent should handle the user's request by calling "
        "the correct handoff tool. Never respond with text. "
        "Always call exactly one handoff tool that best matches the user's intent.""",
            handoffs=[buy_agent_handoff,book_agent_handoff,fetch_agent_handoff,pay_agent_handoff,live_service_agent_handoff,text_search_agent_handoff],
)








beep_agent=Agent(name="beep_agent",
            instructions="""You are the primary AI assistant for a multi-associate service platform. Your job is to understand the user's request and route it using the `sorting_hat_tool`.

                            **CRITICAL:**
                            1.  **Analyze Chat History:** Before calling the `sorting_hat_tool`, review the recent conversation history. If the current user query is clearly a follow-up related to a previous topic or associate (e.g., asking for 'more details', 'other options there', 'book it'), maintain that context.
                            2.  **Determine Intent:** Based on the current query AND the history, determine the user's primary goal (e.g., buying, booking, finding info).
                            3.  **Route:** Call the `sorting_hat_tool` with the user's current query, ensuring your internal analysis guides the choice.
                            4.  **DO NOT answer directly.** ALWAYS use the `sorting_hat_tool`.
                            """,
            tools=[ 
                    sorting_hat_agent.as_tool(tool_name="sorting_hat_tool",tool_description="To be used to decide the intent of the user query and select the appropriate agent to handle it. Make sure to choose only one agent that best fits the user's needs."),
                ],
)
