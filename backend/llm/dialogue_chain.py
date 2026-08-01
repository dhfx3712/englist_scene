from .prompt_loader import rule_loader
from .volc_llm import llm


async def generate_english_dialogue(scene: str, topic: str, word_list: list, user_require: str):
    """生成英语对话（使用最简单的提示词测试）"""
    # 使用最简单的提示词，先确保 LLM 能正常返回
    simple_prompt = f"Please generate a short English dialogue about {topic} in {scene} scene. Use these words: {', '.join(word_list[:5])}."
    
    messages = [("user", simple_prompt)]
    response = await llm.ainvoke(messages)
    return response.content
