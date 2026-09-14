import asyncio
import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file first
load_dotenv(Path(__file__).parent / ".env")

# Now import llm_client
from llm_volc_responses.client import llm_client

async def test():
    print("Testing llm_client...")
    print(f"ARK_API_KEY: {os.getenv('AMD_API_KEY')[:10]}...")
    try:
        response = await llm_client.invoke(
            session_id="test-session-123",
            user_query="Hello, world! Please respond with a short English sentence."
        )
        print("Response:", response)
        await llm_client.clear_session("test-session-123")
    except Exception as e:
        print("Error:", e)
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test())
