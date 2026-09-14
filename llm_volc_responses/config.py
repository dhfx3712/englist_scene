import os
from pathlib import Path
from dotenv import load_dotenv

# 项目根目录
BASE_DIR = Path(__file__).parent.parent

# Load .env file from parent directory
env_path = BASE_DIR / ".env"
load_dotenv(env_path)

# 火山 CodingPlan 配置（复用现有环境变量）
AMD_API_KEY = os.getenv('AMD_API_KEY', 'your-amd-api-key')
AMD_BASE_URL = os.getenv('AMD_BASE_URL', 'https://developer.amd.com.cn/radeon/api/v1')
MODEL_NAME = os.getenv('AMD_MODEL_NAME', 'Qwen3.8-Flash-Next')
REASONING_EFFORT = os.getenv('REASONING_EFFORT', 'low')

# LLM 配置
TEMPERATURE = 0.4
MAX_OUTPUT_TOKENS = 4000
TIMEOUT = 600.0    # 异步任务模式下允许后台最长10分钟生成

# 加载 Agent 规则文件路径
IDENTITY_MD_PATH = BASE_DIR / "agent_rules" / "IDENTITY.md"
AGENTS_MD_PATH = BASE_DIR / "agent_rules" / "AGENTS.md"
