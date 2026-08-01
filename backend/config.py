import os
from pathlib import Path

# 项目根目录
BASE_DIR = Path(__file__).parent.parent

# 火山 CodingPlan 配置
VOLC_API_KEY = os.getenv('ARK_API_KEY', 'your-volc-api-key')
VOLC_BASE_URL = os.getenv('VOLC_BASE_URL', 'https://ark.cn-beijing.volces.com/api/coding/v3')
MODEL_NAME = os.getenv('MODEL_NAME', 'doubao-seed-2.0-lite')

# 规则文件目录
RULES_DIR = BASE_DIR / 'agent_rules'

# LLM 配置
TEMPERATURE = 0.72
MAX_TOKENS = 1500
TIMEOUT = 30
