import os
from pathlib import Path
from dotenv import load_dotenv

# 项目根目录
BASE_DIR = Path(__file__).parent.parent

# Load .env file from parent directory
env_path = BASE_DIR / ".env"
load_dotenv(env_path)

# 火山 CodingPlan 配置（复用现有环境变量）
VOLC_API_KEY = os.getenv('ARK_API_KEY', 'your-volc-api-key')
VOLC_BASE_URL = os.getenv('VOLC_BASE_URL', 'https://ark.cn-beijing.volces.com/api/coding/v3')
MODEL_NAME = os.getenv('MODEL_NAME', 'doubao-seed-2.0-lite')

# LLM 配置
TEMPERATURE = 0.1
MAX_OUTPUT_TOKENS = 8192
TIMEOUT = 120.0

# 加载 Agent 规则文件路径
IDENTITY_MD_PATH = BASE_DIR / "agent_rules" / "IDENTITY.md"
AGENTS_MD_PATH = BASE_DIR / "agent_rules" / "AGENTS.md"
