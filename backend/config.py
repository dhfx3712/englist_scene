import os
import logging
import sys
from pathlib import Path

# 项目根目录
BASE_DIR = Path(__file__).parent.parent

# 火山 CodingPlan 配置
#VOLC_API_KEY = os.getenv('ARK_API_KEY', 'your-volc-api-key')
#VOLC_BASE_URL = os.getenv('VOLC_BASE_URL', 'https://ark.cn-beijing.volces.com/api/coding/v3')
#MODEL_NAME = os.getenv('MODEL_NAME', 'doubao-seed-2.0-lite')



AMD_API_KEY = os.getenv('AMD_API_KEY', 'your-amd-api-key')
AMD_BASE_URL = os.getenv('AMD_BASE_URL', 'https://developer.amd.com.cn/radeon/api/v1')
MODEL_NAME = os.getenv('AMD_MODEL_NAME', 'Qwen3.8-Flash-Next')
REASONING_EFFORT = os.getenv('REASONING_EFFORT', 'low')

# 规则文件目录
RULES_DIR = BASE_DIR / 'agent_rules'

# LLM 配置
TEMPERATURE = 0.4
MAX_TOKENS = 4000
TIMEOUT = 600.0

# 配置日志
def setup_logger(name="app"):
    logger = logging.getLogger(name)
    
    # 如果已经配置过，直接返回
    if logger.handlers:
        return logger
    
    logger.setLevel(logging.DEBUG)
    
    # 创建格式
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # 控制台处理器
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # 文件处理器
    log_dir = BASE_DIR / "logs"
    log_dir.mkdir(exist_ok=True)
    
    file_handler = logging.FileHandler(log_dir / "app.log", encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    # 错误日志单独文件
    error_handler = logging.FileHandler(log_dir / "error.log", encoding="utf-8")
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(formatter)
    logger.addHandler(error_handler)
    
    return logger

# 获取默认logger
logger = setup_logger()
