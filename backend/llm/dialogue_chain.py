from .prompt_loader import rule_loader
from .volc_llm import llm


async def generate_english_dialogue(scene: str, topic: str, word_list: list, user_require: str):
    """生成英语对话（使用最简单的提示词测试）"""
    # 走 agent_rules 完整提示词体系（身份+规则+格式模板）
    system_prompt = rule_loader.build_system_prompt()
    user_prompt = rule_loader.build_user_prompt(
        scene=scene,
        topic=topic,
        word_list=word_list,
        user_require=user_require,
    )

    messages = [
        ("system", system_prompt),
        ("human", user_prompt),
    ]
    
    response = await llm.ainvoke(messages)
    return response.content
