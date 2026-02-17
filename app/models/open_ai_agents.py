from app.beep_agents import beep_agent
from agents import Runner, trace
from agents.memory.openai_conversations_session import OpenAIConversationsSession
import asyncio
import os
from dotenv import load_dotenv

load_dotenv()
openai_api_key = os.getenv("OPENAI_API_KEY")


async def run_agent_turn(runner: Runner, session: OpenAIConversationsSession, query: str):
    response = await runner.run(starting_agent=beep_agent, input=query, session=session)
    print(response)

async def chat_loop():
    """Handles the continuous chat interaction."""
    runner = Runner()
    session = OpenAIConversationsSession()

    print("Starting chat with Beep Agent. Type 'quit' to exit.")
    while True:
        try:
            query = input("You: ")
            if query.strip().lower() == 'quit':
                print("Ending chat. Goodbye!")
                break
            if not query.strip():
                continue

            await run_agent_turn(runner, session, query)

        except EOFError: 
            print("\nEnding chat. Goodbye!")
            break
        except KeyboardInterrupt: # Handles Ctrl+C
            print("\nEnding chat. Goodbye!")
            break
        except Exception as e:
            print(f"\nAn error occurred: {e}")
            


if __name__ == "__main__":
    try:
        asyncio.run(chat_loop())
    except KeyboardInterrupt:
        print("\nChat exited.")