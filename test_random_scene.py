import asyncio
import random
import sys
import re
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from llm_volc_responses.client import llm_client

SCENES = {
    "校园学习": ["作业考试", "毕业升学", "选课注册", "图书馆"],
    "日常生活": ["租房住宿", "购物消费", "餐饮社交", "家务起居"],
    "职场工作": ["求职招聘", "日常办公", "职业发展", "薪资福利"],
    "科技网络": ["技术应用", "网络安全", "智能产品", "数字生活"],
    "自然环境": ["气候灾害", "生态保护", "可持续生活", "能源资源"],
    "健康医疗": ["就医诊疗", "心理健康", "日常保健", "营养代谢"],
    "社会民生": ["城市发展", "养老福利", "公平安全", "人口现象"],
    "经济商业": ["宏观经济", "企业经营", "国际贸易", "消费市场"],
    "文化娱乐": ["传统文化", "文旅休闲", "传媒娱乐", "艺术展览"]
}

SCENE_WORDS = {
    "校园学习": ["assignment", "deadline", "essay", "scholarship", "exam", "curriculum", "credit", "seminar"],
    "日常生活": ["apartment", "shopping", "restaurant", "subway", "schedule", "rent", "budget", "transport"],
    "职场工作": ["interview", "resume", "meeting", "promotion", "salary", "colleague", "project", "deadline"],
    "科技网络": ["internet", "software", "security", "digital", "application", "technology", "network", "data"],
    "自然环境": ["climate", "pollution", "energy", "recycle", "environment", "sustainability", "eco-friendly", "conservation"],
    "健康医疗": ["doctor", "hospital", "medicine", "health", "exercise", "nutrition", "treatment", "wellness"],
    "社会民生": ["city", "population", "education", "safety", "policy", "community", "development", "welfare"],
    "文化娱乐": ["travel", "hotel", "movie", "sports", "music", "leisure", "vacation", "entertainment"],
    "经济商业": ["money", "market", "investment", "company", "economy", "finance", "business", "trade"]
}

# Static lists (condensed, comma-separated)
TENSES = "一般现在时,一般过去时,一般将来时,现在进行时,过去进行时,将来进行时,现在完成时,过去完成时"
GERUND_CATS = "规则管控类,合作互动类,取舍选择类,增减分配类,学习吸收类,创造建设类,破坏损耗类,回报付出类,比较对比类,储存留存类,消除弥补类,参与投入类,批评指责类,鼓励倡导类"
PATTERN_CATS = "观点表达类,建议推荐类,请求求助类,询问探询类,意愿打算类,情感态度类,条件假设类,总结逻辑类,引用陈述类,要求义务类,特殊句式类,日常交际类"


def load_relevant_doc_content(scene: str, topic: str) -> str:
    """Load only relevant sections from 场景常用单词.md for current scene/topic"""
    doc_path = Path(__file__).parent / "场景常用单词.md"
    if not doc_path.exists():
        return ""
    
    content = doc_path.read_text(encoding="utf-8")
    # Map to possible scene headers in doc
    scene_header_map = {
        "校园学习": "校园学习场景",
        "日常生活": "日常生活场景",
        "职场工作": "职场工作场景",
        "科技网络": "科技网络场景",
        "自然环境": "自然环境场景",
        "健康医疗": "健康医疗场景",
        "社会民生": "社会民生场景",
        "文化娱乐": "文化娱乐场景",
        "经济商业": "经济商业场景"
    }
    target_scene_header = scene_header_map.get(scene, scene)
    
    # Extract scene section
    scene_sections = re.split(r"# (一、|二、|三、|四、|五、|六、|七、|八、|九、)", content)
    relevant_scene = ""
    for i in range(1, len(scene_sections), 2):
        sec_num = scene_sections[i]
        sec_content = scene_sections[i+1] if (i+1) < len(scene_sections) else ""
        if target_scene_header in sec_content:
            relevant_scene = sec_num + sec_content
            break
    
    # Extract relevant topic from scene section
    if not relevant_scene:
        return ""
    
    # Try to find the topic (note: doc topics might not match exactly, use best effort)
    topic_sections = re.split(r"## 细分主题 \d+：", relevant_scene)
    if len(topic_sections) > 1:
        # Just take the first topic section as fallback if no exact match
        relevant_topic = topic_sections[1].strip()
        # Take first 1500 chars to keep it short
        return relevant_topic[:1500]
    return relevant_scene[:1500]


async def test_random_scene():
    print("=" * 80)
    print("🎲 随机场景对话生成测试")
    print("=" * 80)

    scene = random.choice(list(SCENES.keys()))
    topics = SCENES[scene]
    topic = random.choice(topics)
    words = SCENE_WORDS[scene][:8]

    print(f"\n📍 场景: {scene}")
    print(f"📝 主题: {topic}")
    print(f"📚 词汇: {', '.join(words)}")

    doc_content = load_relevant_doc_content(scene, topic)

    user_query = f"""任务上下文：
场景：{scene}
主题：{topic}
要求：自然流畅的应试对话
词汇：{', '.join(words)}

输出模板（严格遵循）：
本次复习对话：随机抽取场景：{scene}
人物：A（贴合场景身份）、B（贴合场景身份）
对话（8-12轮，每轮结构：
[角色]：[英文原句]
【使用句型】[文档原句型+分类]
【核心词汇】[动名词（14大类）]
【所用时态】[8大时态]
翻译：[中文释义]）

配套复盘清单：
一、对话收录动名词词汇及分类（逐条）
二、对话使用高分句型汇总（逐条：分类+原句型）
三、覆盖时态&场景用法：
- 一般现在时：长期常态
- 一般过去时：过去单次经历
- 一般将来时：未来计划
- 现在进行时：当下行为
- 过去进行时：过去某时刻进行
- 将来进行时：将来某时段持续
- 现在完成时：过去到当下积累
- 过去完成时：过去动作前完成

格式规范：
- 标题固定，对话编号连续
- 标注顺序：【使用句型】→【核心词汇】→【所用时态】
- 词汇/句型来自文档
- 场景名称用9大一级场景原文

参考数据：
时态：{TENSES}
动名词分类：{GERUND_CATS}
句型分类：{PATTERN_CATS}
---
文档素材（仅参考）：
{doc_content}
"""

    session_id = f"test-{random.randint(1000, 9999)}"
    print(f"\n🔗 会话ID: {session_id}")
    print("\n⏳ 生成中...")

    try:
        response = await llm_client.invoke(session_id=session_id, user_query=user_query)
        print("\n✅ 成功！")
        print("=" * 80)
        print(response)
        print("=" * 80)
        await llm_client.clear_session(session_id)
        print("\n🧹 会话清理")
    except Exception as e:
        print(f"\n❌ 错误: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(test_random_scene())
