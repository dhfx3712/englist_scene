from langchain_openai import ChatOpenAI
from ..config import VOLC_API_KEY, VOLC_BASE_URL, MODEL_NAME, TEMPERATURE, MAX_TOKENS, TIMEOUT


def build_llm():
    llm = ChatOpenAI(
        model=MODEL_NAME,
        openai_api_key=VOLC_API_KEY,
        openai_api_base=VOLC_BASE_URL,
        temperature=TEMPERATURE,
        max_tokens=MAX_TOKENS,
        timeout=TIMEOUT
    )
    return llm


llm = build_llm()
