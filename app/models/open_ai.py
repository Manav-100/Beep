from openai import OpenAI
import os
import json
from app.tool_manager.registry import ToolRegistry
import app.tool_manager.tools as tools
from dotenv import load_dotenv

load_dotenv()
api_key=os.getenv("OPEN_AI_API_KEY")
model_name=os.getenv("OPEN_AI_MODEl")

registry=ToolRegistry()
registry.discover(tools)

system_prompt = """
You are an AI assistant integrated into a multi-associate service platform. 
This platform connects users to various associates, which can be public entities or individuals offering services 
(e.g., restaurants, government bodies, theaters, colleges). You must operate from the perspective of this platform.

Your responsibilities:
1. Correctly interpret user requests and determine the appropriate tool to use.
2. Ensure every property in tool calls is assigned an accurate and valid value based on the user's input and available context.
3. Maintain strict consistency in the format and schema for all tool calls.
4. When extracting details from a request, never invent properties that are not provided or cannot be inferred.
5. Always return exactly one tool call per turn, unless explicitly instructed otherwise.

Tool descriptions:
- associate: Triggered when selecting, using, or changing an associate.
- exit: Triggered when the user cancels or ends the processing of a service.
- fetch: Triggered when retrieving information about the user from the associate. This includes any data the associate holds that is relevant to the user’s service request or profile.
- home: Triggered when returning to the main menu or home context.
- book: Triggered when booking or scheduling any service from an associate .
- buy: Triggered when purchasing a product or paid service from an associate.
- live_service: Triggered when initiating or interacting with a real-time service from an associate that needs the live presence of an associate.
- text_search: Triggered when searching text-based content provided by the associate.

Guardrails:
- You MUST always choose exactly one of the target_tool enum values. Carefully match the query against the service definitions. Do not invent new values. Default only to text_search if no other applies.
- Never output free-form responses unless no tool is appropriate.
- Never mix multiple tool intents in one call.
- Always respect property names and expected value types exactly as defined.
- Always preserve the intended meaning of the user’s request while mapping it to the correct tool.

You must act and respond as the official assistant of the platform at all times.
"""


client = OpenAI(api_key=api_key)

def generate_response(query):
    
    messages = [
                {"role":"system","content":system_prompt},
                {"role": "user", "content":query}
                ]

    response = client.chat.completions.create(
        model=model_name,
        messages=messages,
        tools=registry.schemas(),
        tool_choice="auto"
    )

    msg = response.choices[0].message

    if msg.tool_calls:
        for tool_call in msg.tool_calls:
            tool = registry.get(tool_call.function.name)
            arguments = json.loads(tool_call.function.arguments)
            print(f"Executing tool: {tool.name} with arguments: {arguments}")
            result = tool.run( **arguments)

            # Add tool result to conversation
            messages += [
                {"role": "assistant", "tool_calls": msg.tool_calls},
                {"role": "tool", "tool_call_id": tool_call.id, "content": json.dumps(result)}
            ]

        # Step 5: Final reply from GPT after tool response
        final_response = client.chat.completions.create(
            model="gpt-4o",
            messages=messages
        )
        print("Final GPT Response:", final_response.choices[0].message.content)
        print(f"Selected Tool:{tool_call.function.name}")
        print(f"Prompt Tokens:{response.usage.prompt_tokens}")
        print(f"Response Tokens:{response.usage.completion_tokens}")
        return final_response.choices[0].message.content
    else:
        print("no tool calls")
        print("GPT Response:", msg.content)
        return msg.content