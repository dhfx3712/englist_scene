import os
from pathlib import Path
from llm_volc_responses.client import llm_client

print(f"ARK_API_KEY: {os.getenv('AMD_API_KEY')}")
print(f"VOLC_BASE_URL: {os.getenv('AMD_BASE_URL')}")
print(f"MODEL_NAME: {os.getenv('AMD_MODEL_NAME')}")

async def test():
    try:
        result = await llm_client.invoke(session_id="test123", user_query="Hello, world!")
        print(f"LLM Result: {result}")
        await llm_client.clear_session("test123")
    except Exception as e:
        import traceback
        print(f"Error: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    import asyncio
    asyncio.run(test())
