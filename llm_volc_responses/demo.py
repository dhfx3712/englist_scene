import asyncio
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from llm_volc_responses.client import llm_client


async def demo():
    sid = "test-session-001"
    # 第一轮请求：自动加载全部 AGENTS+IDENTITY 长规则
    resp1 = await llm_client.invoke(
        session_id=sid,
        user_query="编写Python函数，使用sqlite3实现批量upsert，支持事务与锁异常捕获"
    )
    print("第一轮返回：\n", resp1)

    # 第二轮：不再重复下发md规则，仅增量对话
    resp2 = await llm_client.invoke(
        session_id=sid,
        user_query="给上面函数增加单元测试代码"
    )
    print("第二轮返回：\n", resp2)

    # 销毁会话
    await llm_client.clear_session(sid)


if __name__ == "__main__":
    asyncio.run(demo())
