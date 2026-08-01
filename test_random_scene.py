import asyncio
import random
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from llm_volc_responses.client import llm_client

# 9大场景及对应的细分主题
SCENES = {
    "校园学习": ["作业与学术写作", "课程与学籍管理", "考试与升学", "图书馆与学习资源"],
    "日常生活": ["租房与住宿", "购物与消费", "餐饮与社交", "交通与出行"],
    "职场工作": ["求职与招聘", "日常办公", "职业发展", "薪资与福利"],
    "科技网络": ["核心技术概念", "网络与信息安全", "智能与数字化生活"],
    "自然环境": ["气候与极端天气", "生态与生物保护", "能源与资源", "可持续发展"],
    "健康医疗": ["就医与诊疗", "疾病与健康风险", "心理与精神健康", "营养与日常保健"],
    "社会民生": ["城市化与城市发展", "人口与养老", "社会公平与公共安全", "教育公平与道德规范"],
    "文化娱乐": ["出行观光与景点", "酒店住宿与出行手续", "户外休闲与运动", "文娱影视与日常消遣"],
    "经济商业": ["个人收支与消费", "市场贸易与企业", "投资与金融市场", "宏观经济与政策"]
}

# 每个场景的一些常用词汇示例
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


def load_document_content():
    """加载单词句型文档内容（用于提示词中）"""
    base_dir = Path(__file__).parent
    scene_words_path = base_dir / "场景常用单词.md"
    sentence_pattern_path = base_dir / "单词句型时态场景汇总.md"
    
    content = ""
    
    if scene_words_path.exists():
        content += "="*80 + "\n"
        content += "【场景常用单词文档】\n"
        content += scene_words_path.read_text(encoding="utf-8")[:5000] + "\n"
        content += "="*80 + "\n"
    
    if sentence_pattern_path.exists():
        content += "【单词句型时态场景汇总文档】\n"
        content += sentence_pattern_path.read_text(encoding="utf-8")[:8000] + "\n"
        content += "="*80 + "\n"
    
    return content


async def test_random_scene():
    """随机选择场景和主题，生成对话"""
    print("="*80)
    print("🎲 随机场景对话生成测试（完整版）")
    print("="*80)

    # 随机选择场景
    scene = random.choice(list(SCENES.keys()))
    topics = SCENES[scene]
    topic = random.choice(topics)
    words = SCENE_WORDS[scene]

    print(f"\n📍 随机选择的场景: {scene}")
    print(f"📝 随机选择的主题: {topic}")
    print(f"📚 相关词汇: {', '.join(words[:8])}")

    # 加载文档内容
    doc_content = load_document_content()

    # 构建符合要求的提示词
    user_query = f"""# 当前生成任务基础上下文
选定一级场景：{scene}
细分主题：{topic}
用户自定义生成要求：生成一段自然流畅的应试对话

# 当前主题可用词汇列表
{', '.join(words[:10])}

请根据以上素材，生成符合要求的情景对话。

## 整体固定输出模板（不可修改层级、标题、分段）
本次复习对话：随机抽取场景：{scene}
人物设定：A（贴合场景完整身份）、B（贴合场景完整身份）
完整情景对话（一轮对话一段，每句附带标注 + 翻译）
A：英文完整原句
【使用句型】句型原文（文档内原句）+ 句型分类
【核心词汇】动名词词汇（标注所属 14 大类动名词分类）
【所用时态】八大时态标准名称
翻译：通顺中文释义
B：英文完整原句
【使用句型】句型原文（文档内原句）+ 句型分类
【核心词汇】动名词词汇（标注所属 14 大类动名词分类）
【所用时态】八大时态标准名称
翻译：通顺中文释义
……（持续至 8–12 轮对话，编号连续）
配套复习复盘清单
一、对话收录动名词词汇及分类
动名词单词 1（XX 大类）；
动名词单词 2（XX 大类）；
……（逐条列出对话全部动名词）
二、对话使用高分句型汇总
句型分类 1：文档原句型例句
句型分类 2：文档原句型例句
……（逐条列出对话用到的全部句型分类 + 原文句型）
三、覆盖时态 & 场景用法
一般现在时：描述该场景下长期常态、固有习惯
一般过去时：回顾场景内过去单次发生的经历
一般将来时：表述场景内单纯未来计划、客观趋势
现在进行时：对话当下正在开展的行为
过去进行时：描述过去某一时间点正在进行的场景行为
将来进行时：将来某个固定时段持续进行的场景活动
现在完成时：从过去延续到当下、有积累结果的场景行为
过去完成时：过去某动作前就已经完成的前置行为

## 格式硬性规范
标题、二级、三级标题文字完全固定，不得改写、删减；
对话编号阿拉伯数字连续，一轮对话单独一段；
【使用句型】【核心词汇】【所用时态】三个标注固定顺序，不可调换；
复盘清单三大子标题固定，条目使用数字有序列表；
所有英文词汇、句型严格复刻文档原文，大小写、搭配完全统一；
无多余空行、无额外插图、无拓展备注，仅保留模板规定内容；
场景名称严格使用文档 9 大一级场景原文。

## 时态标准固定名称（统一书写，不简写）
一般现在时
一般过去时
一般将来时
现在进行时
过去进行时
将来进行时
现在完成时
过去完成时

## 14 大类动名词标准分类名称（标注必须完整原文）
规则管控类
合作互动类
取舍选择类
增减分配类
学习吸收类
创造建设类
破坏损耗类
回报付出类
比较对比类
储存留存类
消除弥补类
参与投入类
批评指责类
鼓励倡导类

## 12 大类万能句型标准分类名称（标注必须完整原文）
观点表达类
建议推荐类
请求求助类
询问探询类
意愿打算类
情感态度类
条件假设类
总结逻辑类
引用陈述类
要求义务类
特殊句式类
日常交际类

---

## 参考文档内容（仅用于素材参考，不要在输出中提及）
{doc_content}
"""

    session_id = f"test-{random.randint(1000, 9999)}"

    print(f"\n🔗 会话ID: {session_id}")
    print("\n⏳ 正在生成对话（这可能需要一些时间）...")

    try:
        response = await llm_client.invoke(
            session_id=session_id,
            user_query=user_query
        )

        print("\n✅ 对话生成成功！")
        print("="*80)
        print(response)
        print("="*80)

        # 清理会话
        await llm_client.clear_session(session_id)
        print("\n🧹 会话已清理")

    except Exception as e:
        print(f"\n❌ 发生错误: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(test_random_scene())
