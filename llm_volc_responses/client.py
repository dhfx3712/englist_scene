import asyncio
import json
from typing import Optional, Dict, List
from pathlib import Path
import aiohttp
from dataclasses import dataclass, field

from .config import (
    AMD_API_KEY,
    AMD_BASE_URL,
    MODEL_NAME,
    REASONING_EFFORT,
    TEMPERATURE,
    MAX_OUTPUT_TOKENS,
    TIMEOUT,
    IDENTITY_MD_PATH,
    AGENTS_MD_PATH
)


@dataclass
class SessionContext:
    """单会话上下文管理器"""
    session_id: str
    loaded_base_rules: bool = False    # 是否已经下发 IDENTITY+AGENTS 长规则
    history: List[Dict] = field(default_factory=list)  # 对话历史，使用标准消息格式


class VolcCodingResponsesClient:
    def __init__(self):
        self.api_key = AMD_API_KEY
        self.base_url = AMD_BASE_URL.rstrip("/")
        self.model = MODEL_NAME
        self.temperature = TEMPERATURE
        self.reasoning_effort = REASONING_EFFORT
        self.max_output_tokens = MAX_OUTPUT_TOKENS
        self.timeout = aiohttp.ClientTimeout(total=TIMEOUT)

        # 全局静态规则，进程启动一次性加载 MD 文件
        self.base_rule_text: str = self._load_all_rules()
        # 会话内存池（简易内存缓存；分布式部署需替换redis）
        self.sessions: Dict[str, SessionContext] = {}

    def _load_all_rules(self) -> str:
        """一次性读取 IDENTITY.md + AGENTS.md"""
        identity = Path(IDENTITY_MD_PATH).read_text(encoding="utf-8")
        agent_rule = Path(AGENTS_MD_PATH).read_text(encoding="utf-8")
        full_text = (
            "# ====== IDENTITY.md ======\n"
            f"{identity}\n\n"
            "# ====== AGENTS.md ======\n"
            f"{agent_rule}\n\n"
        )
        return full_text

    def get_or_create_session(self, session_id: str) -> SessionContext:
        if session_id not in self.sessions:
            self.sessions[session_id] = SessionContext(session_id=session_id)
        return self.sessions[session_id]

    def build_request_messages(self, session: SessionContext, user_query: str) -> List[Dict]:
        """
        构造 ChatCompletions messages 数组
        首轮会话：注入全部长规则作为 system 消息 + 用户请求
        后续轮次：仅传入历史对话 + 当前query
        """
        messages = []

        if not session.loaded_base_rules:
            # 首次会话，加载全部基础规则作为 system 消息
            messages.append({
                "role": "system",
                "content": self.base_rule_text
            })

        # 追加历史对话
        messages.extend(session.history)

        # 当前用户最新任务
        messages.append({
            "role": "user",
            "content": user_query
        })
        return messages

    async def invoke(self, session_id: str, user_query: str) -> str:
        """主调用入口 - 使用标准 ChatCompletions API"""
        session = self.get_or_create_session(session_id)
        messages = self.build_request_messages(session, user_query)

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": self.model,
            "messages": messages,
            "reasoning_effort": self.reasoning_effort,
            "temperature": self.temperature,
            "max_tokens": self.max_output_tokens
        }

        async with aiohttp.ClientSession(timeout=self.timeout) as http_session:
            async with http_session.post(
                url=f"{self.base_url}/chat/completions",
                headers=headers,
                data=json.dumps(payload, ensure_ascii=False).encode("utf-8")
            ) as resp:
                resp.raise_for_status()
                resp_json = await resp.json()

        # 解析标准 ChatCompletions 返回格式
        output_text = ""
        if "choices" in resp_json and len(resp_json["choices"]) > 0:
            output_text = resp_json["choices"][0]["message"]["content"]

        # 更新会话状态
        session.history.append({"role": "user", "content": user_query})
        session.history.append({"role": "assistant", "content": output_text})
        session.loaded_base_rules = True
        return output_text

    async def clear_session(self, session_id: str):
        """清理会话缓存"""
        if session_id in self.sessions:
            del self.sessions[session_id]


# 全局单例
llm_client = VolcCodingResponsesClient()
