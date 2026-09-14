from langchain_openai import ChatOpenAI
from ..config import AMD_API_KEY, AMD_BASE_URL, MODEL_NAME, TEMPERATURE, MAX_TOKENS, TIMEOUT, REASONING_EFFORT

def build_llm():
    llm = ChatOpenAI(
        model=MODEL_NAME,
        openai_api_key=AMD_API_KEY,
        openai_api_base=AMD_BASE_URL,
        temperature=TEMPERATURE,
        max_tokens=MAX_TOKENS,
        timeout=TIMEOUT,
        reasoning_effort=REASONING_EFFORT,
    )
    return llm


llm = build_llm()
