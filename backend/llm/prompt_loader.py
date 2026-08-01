from pathlib import Path
from jinja2 import Template
from ..config import RULES_DIR


class AgentRuleLoader:
    def __init__(self):
        # 启动一次性加载所有静态规则
        self.identity = self._read_md("IDENTITY.md")
        self.exec_rule = self._read_md("AGENTS.md")
        self.format_rule = self._read_md("format_spec.md")
        self.task_template = Template(self._read_md("dialogue_task.tpl"))

    def _read_md(self, filename: str) -> str:
        fp = RULES_DIR / filename
        with open(fp, "r", encoding="utf-8") as f:
            return f.read().strip()

    def build_system_prompt(self) -> str:
        """组装固定系统指令（永久约束，每次请求必带）"""
        segments = [
            "# Identity\n",
            self.identity
        ]
        return "\n".join(segments)

    def build_user_prompt(self, scene: str, topic: str, word_list: list, user_require: str):
        """渲染动态任务内容"""
        words_text = ",".join(word_list)
        return self.task_template.render(
            scene=scene,
            topic=topic,
            word_list=words_text,
            user_require=user_require
        )

    def get_langchain_messages(self, scene, topic, word_list, user_require):
        """产出LangChain标准消息数组"""
        sys_content = self.build_system_prompt()
        human_content = self.build_user_prompt(scene, topic, word_list, user_require)
        return [
            ("system", sys_content),
            ("human", human_content)
        ]


# 全局单例，项目启动加载一次
rule_loader = AgentRuleLoader()
