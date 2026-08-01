import asyncio
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

async def main():
    print("=== 测试二级拆分后的提示词系统 ===\n")
    
    from backend.llm.volc_llm import llm
    from backend.llm.prompt_loader import rule_loader
    
    # 测试规则加载
    print("1. 检查各部分规则长度:")
    core_system = rule_loader.build_system_prompt()
    print(f"   - 核心系统规则长度: {len(core_system)} 字符")
    print(f"   - 核心系统规则内容:\n{repr(core_system[:200])}...\n")
    
    # 测试用户提示词组装
    print("2. 测试用户提示词组装:")
    test_user_prompt = rule_loader.build_user_prompt(
        scene="校园生活",
        topic="作业讨论",
        word_list=["deadline", "assignment", "essay"],
        user_require="请生成一个关于赶作业的对话"
    )
    print(f"   - 用户提示词总长度: {len(test_user_prompt)} 字符")
    print(f"   - 用户提示词前300字符:\n{test_user_prompt[:300]}...\n")
    
    # 测试完整消息数组
    print("3. 测试完整LangChain消息数组:")
    messages = rule_loader.get_langchain_messages(
        scene="校园生活",
        topic="作业讨论",
        word_list=["deadline", "assignment", "essay"],
        user_require="请生成一个关于赶作业的对话,每次随机从文档 9 大一级场景里挑选 1 个作为对话唯一背景（校园学习 / 日常生活 / 职场工作 / 科技网络 / 自然环境 / 健康医疗 / 社会民生 / 旅游休闲 / 经济金融），必须调用文档里 14 大类动名词核心词（规则管控 / 合作互动 / 取舍选择 / 增减分配 / 学习吸收 / 创造建设 / 破坏损耗 / 回报付出 / 比较对比 / 储存留存 / 消除弥补 / 参与投入 / 批评指责 / 鼓励倡导）全程对话不能跳出该场景，情节逻辑贴合真实生活"
    )
    print(f"   - 消息数量: {len(messages)}")
    for role, content in messages:
        print(f"   - {role}: {len(content)} 字符")
    
    # 测试实际LLM调用
    print("\n4. 测试实际LLM调用:")
    try:
        response = await llm.ainvoke(messages)
        print(f"   - 响应长度: {len(response.content)} 字符")
        print(f"   - 响应前500字符:\n{response.content}...")
    except Exception as e:
        print(f"   - 调用失败: {e}")

if __name__ == "__main__":
    asyncio.run(main())
