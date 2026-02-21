"""
配置管理 - 增强版
支持多环境配置、角色权重配置、模型参数配置
"""
import os
from pathlib import Path
from typing import Optional, Dict, List
from pydantic import Field
from pydantic_settings import BaseSettings
from dotenv import load_dotenv
from enum import Enum

# 加载环境变量
load_dotenv()


class Environment(Enum):
    """运行环境"""
    DEVELOPMENT = "development"
    PRODUCTION = "production"
    TESTING = "testing"


class Settings(BaseSettings):
    """应用配置"""
    
    # ==================== 项目路径 ====================
    BASE_DIR: Path = Path(__file__).parent.parent
    DATA_DIR: Path = BASE_DIR / "data"
    
    # ==================== 运行环境 ====================
    ENVIRONMENT: str = "development"
    
    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT == "production"
    
    @property
    def is_development(self) -> bool:
        return self.ENVIRONMENT == "development"
    
    # ==================== 数据库配置 ====================
    DATABASE_URL: str = "sqlite:///./data/memories.db"
    DATABASE_POOL_SIZE: int = 5
    
    # ==================== LLM配置 ====================
    # 默认提供商和模型 (启动时直接使用)
    DEFAULT_PROVIDER: str = "openai"  # openai, anthropic, qwen, zhipu, deepseek
    DEFAULT_MODEL: str = "gpt-3.5-turbo"
    
    # OpenAI
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_BASE_URL: Optional[str] = None
    OPENAI_MODEL: str = "gpt-3.5-turbo"
    
    # Anthropic
    ANTHROPIC_API_KEY: Optional[str] = None
    ANTHROPIC_BASE_URL: Optional[str] = None
    ANTHROPIC_MODEL: str = "claude-3-sonnet-20240229"
    
    # 阿里云通义千问
    DASHSCOPE_API_KEY: Optional[str] = None
    QWEN_MODEL: str = "qwen-turbo"
    
    # 智谱GLM
    ZHIPU_API_KEY: Optional[str] = None
    GLM_MODEL: str = "glm-4"
    
    # DeepSeek
    DEEPSEEK_API_KEY: Optional[str] = None
    DEEPSEEK_BASE_URL: str = "https://api.deepseek.com/v1"
    DEEPSEEK_MODEL: str = "deepseek-chat"
    
    # 本地模型 (可选)
    LOCAL_MODEL_ENDPOINT: Optional[str] = None
    LOCAL_MODEL_KEY: Optional[str] = None
    
    # 模型生成参数
    DEFAULT_TEMPERATURE: float = 0.7
    DEFAULT_MAX_TOKENS: int = 4096
    DEFAULT_TOP_P: float = 1.0
    DEFAULT_STREAM: bool = False
    
    # Token限制
    DAILY_TOKEN_LIMIT: int = 100000
    ENABLE_TOKEN_MONITOR: bool = True
    
    # ==================== MemOS配置 ====================
    MEMOS_BASE_URL: str = "https://memos.memtensor.cn/api/openmem/v1"
    MEMOS_API_KEY: Optional[str] = None  # Bearer Token，从控制台获取
    
    # ==================== 用户配置 ====================
    DEFAULT_USER_ID: str = "default_user"
    
    # ==================== 日志配置 ====================
    LOG_LEVEL: str = "INFO"
    LOG_FILE_ENABLED: bool = True
    LOG_FILE_MAX_SIZE: str = "10 MB"
    LOG_FILE_RETENTION: str = "30 days"
    
    # ==================== 角色权重配置 ====================
    ROLE_WEIGHTS: Dict[str, float] = Field(default_factory=lambda: {
        "strategist": 1.0,    # 战略顾问
        "critic": 0.9,        # 批判者
        "innovator": 0.8,     # 创新者
        "prudent": 0.9,       # 审慎官
        "analyst": 0.85,      # 数据分析师
        "empath": 0.75        # 情感顾问
    })
    
    # ==================== 决策引擎配置 ====================
    DECISION_COMPLEXITY_THRESHOLD: Dict[str, int] = Field(default_factory=lambda: {
        "simple": 2,
        "moderate": 5,
        "complex": 8
    })
    
    # 决策类型自动检测关键词
    DECISION_TYPE_KEYWORDS: Dict[str, List[str]] = Field(default_factory=lambda: {
        "career": ["工作", "职业", "跳槽", "升职", "转行", "求职", "offer", "辞职", "创业"],
        "relationship": ["关系", "朋友", "家人", "伴侣", "沟通", "冲突", "感情", "婚姻", "恋爱"],
        "financial": ["投资", "理财", "消费", "储蓄", "买房", "贷款", "股票", "基金", "保险"],
        "life": ["人生", "规划", "目标", "梦想", "意义", "价值", "方向", "选择"],
        "learning": ["学习", "技能", "课程", "培训", "提升", "成长", "考研", "考证"],
        "health": ["健康", "运动", "饮食", "睡眠", "医疗", "减肥", "养生"]
    })
    
    # ==================== 记忆系统配置 ====================
    MEMORY_MAX_INSIGHTS: int = 100
    MEMORY_MAX_DECISIONS: int = 500
    MEMORY_CLEANUP_DAYS: int = 90  # 低优先级记忆保留天数
    
    # 记忆检索配置
    MEMORY_RETRIEVAL_TOP_K: int = 5
    MEMORY_RELEVANCE_THRESHOLD: float = 0.3
    
    # ==================== 对话配置 ====================
    CONVERSATION_MAX_HISTORY: int = 20
    CONVERSATION_CONTEXT_WINDOW: int = 4096
    CONVERSATION_SUMMARY_THRESHOLD: int = 10  # 超过此轮数自动摘要
    
    # ==================== CLI配置 ====================
    CLI_ENABLE_RICH_OUTPUT: bool = True
    CLI_ENABLE_STREAM_OUTPUT: bool = True
    CLI_PROMPT_STYLE: str = "cyan"
    
    # ==================== 功能开关 ====================
    ENABLE_AUTO_PROFILE_UPDATE: bool = True
    ENABLE_AUTO_INSIGHT_EXTRACTION: bool = True
    ENABLE_PREFERENCE_LEARNING: bool = True
    ENABLE_GROWTH_TRACKING: bool = True
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # 确保数据目录存在
        self.DATA_DIR.mkdir(parents=True, exist_ok=True)
        
        # 创建子目录
        (self.DATA_DIR / "logs").mkdir(parents=True, exist_ok=True)
        (self.DATA_DIR / "exports").mkdir(parents=True, exist_ok=True)
    
    def get_role_weight(self, role_name: str) -> float:
        """获取角色权重"""
        return self.ROLE_WEIGHTS.get(role_name, 0.5)
    
    def get_model_for_task(self, task_type: str) -> str:
        """根据任务类型获取推荐模型"""
        task_model_map = {
            "complex": "gpt-4",
            "creative": "claude-3",
            "fast": "gpt-3.5",
            "chinese": "qwen-max"
        }
        return task_model_map.get(task_type, self.DEFAULT_MODEL)
    
    def get_active_provider_config(self) -> Dict:
        """获取当前激活的提供商配置"""
        provider = self.DEFAULT_PROVIDER.lower()
        
        configs = {
            "openai": {
                "provider": "openai",
                "api_key": self.OPENAI_API_KEY,
                "base_url": self.OPENAI_BASE_URL,
                "model": self.OPENAI_MODEL,
            },
            "anthropic": {
                "provider": "anthropic",
                "api_key": self.ANTHROPIC_API_KEY,
                "base_url": self.ANTHROPIC_BASE_URL,
                "model": self.ANTHROPIC_MODEL,
            },
            "qwen": {
                "provider": "qwen",
                "api_key": self.DASHSCOPE_API_KEY,
                "model": self.QWEN_MODEL,
            },
            "zhipu": {
                "provider": "zhipu",
                "api_key": self.ZHIPU_API_KEY,
                "model": self.GLM_MODEL,
            },
            "deepseek": {
                "provider": "deepseek",
                "api_key": self.DEEPSEEK_API_KEY,
                "base_url": self.DEEPSEEK_BASE_URL,
                "model": self.DEEPSEEK_MODEL,
            },
        }
        
        return configs.get(provider, configs["openai"])
    
    def get_available_providers(self) -> List[str]:
        """获取已配置API Key的提供商列表"""
        available = []
        if self.OPENAI_API_KEY:
            available.append("openai")
        if self.ANTHROPIC_API_KEY:
            available.append("anthropic")
        if self.DASHSCOPE_API_KEY:
            available.append("qwen")
        if self.ZHIPU_API_KEY:
            available.append("zhipu")
        if self.DEEPSEEK_API_KEY:
            available.append("deepseek")
        return available
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            "environment": self.ENVIRONMENT,
            "data_dir": str(self.DATA_DIR),
            "default_model": self.DEFAULT_MODEL,
            "log_level": self.LOG_LEVEL,
            "default_user_id": self.DEFAULT_USER_ID,
            "role_weights": self.ROLE_WEIGHTS,
            "features": {
                "auto_profile_update": self.ENABLE_AUTO_PROFILE_UPDATE,
                "auto_insight_extraction": self.ENABLE_AUTO_INSIGHT_EXTRACTION,
                "preference_learning": self.ENABLE_PREFERENCE_LEARNING,
                "growth_tracking": self.ENABLE_GROWTH_TRACKING
            }
        }


# 全局配置实例
settings = Settings()


def get_settings() -> Settings:
    """获取配置实例"""
    return settings


def reload_settings() -> Settings:
    """重新加载配置"""
    global settings
    load_dotenv(override=True)
    settings = Settings()
    return settings
