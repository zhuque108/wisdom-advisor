"""
LLM模型配置 - 增强版
支持多模型提供商、模型参数配置、成本估算
"""
from enum import Enum
from typing import Dict, Optional, List
from pydantic import BaseModel, Field
from dataclasses import dataclass


class ModelProvider(Enum):
    """模型提供商"""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    QWEN = "qwen"      # 阿里云通义千问
    GLM = "glm"        # 智谱GLM
    DEEPSEEK = "deepseek"  # DeepSeek
    LOCAL = "local"    # 本地模型


class ModelTier(Enum):
    """模型层级"""
    FLAGSHIP = "flagship"    # 旗舰模型
    STANDARD = "standard"    # 标准模型
    LITE = "lite"           # 轻量模型


class ModelConfig(BaseModel):
    """模型配置"""
    provider: ModelProvider
    model_name: str
    model_tier: ModelTier = ModelTier.STANDARD
    api_key_env: str
    base_url: Optional[str] = None
    
    # 模型参数
    max_tokens: int = 4096
    context_window: int = 8192
    temperature: float = 0.7
    top_p: float = 1.0
    
    # 成本信息（美元/千tokens）
    input_cost_per_1k: float = 0.0
    output_cost_per_1k: float = 0.0
    
    # 能力标签
    capabilities: List[str] = Field(default_factory=list)
    
    class Config:
        # 不使用 use_enum_values，保持枚举类型以便正确比较
        pass
    
    def estimate_cost(self, input_tokens: int, output_tokens: int) -> float:
        """估算成本"""
        input_cost = (input_tokens / 1000) * self.input_cost_per_1k
        output_cost = (output_tokens / 1000) * self.output_cost_per_1k
        return input_cost + output_cost


# 支持的模型配置
SUPPORTED_MODELS: Dict[str, ModelConfig] = {
    # OpenAI 模型
    "Pro/MiniMaxAI/MiniMax-M2.5": ModelConfig(
        provider=ModelProvider.OPENAI,
        model_name="Pro/MiniMaxAI/MiniMax-M2.5",
        model_tier=ModelTier.FLAGSHIP,
        api_key_env="OPENAI_API_KEY",
        max_tokens=4096,
        context_window=128000,
        input_cost_per_1k=0.01,
        output_cost_per_1k=0.03,
        capabilities=["reasoning", "analysis", "creative", "code"]
    ),
    "gpt-4-turbo": ModelConfig(
        provider=ModelProvider.OPENAI,
        model_name="gpt-4-turbo-preview",
        model_tier=ModelTier.FLAGSHIP,
        api_key_env="OPENAI_API_KEY",
        max_tokens=4096,
        context_window=128000,
        input_cost_per_1k=0.01,
        output_cost_per_1k=0.03,
        capabilities=["reasoning", "analysis", "creative", "code"]
    ),
    "gpt-3.5": ModelConfig(
        provider=ModelProvider.OPENAI,
        model_name="gpt-3.5-turbo",
        model_tier=ModelTier.STANDARD,
        api_key_env="OPENAI_API_KEY",
        max_tokens=4096,
        context_window=16384,
        input_cost_per_1k=0.0005,
        output_cost_per_1k=0.0015,
        capabilities=["conversation", "analysis", "code"]
    ),
    "gpt-3.5-turbo": ModelConfig(
        provider=ModelProvider.OPENAI,
        model_name="gpt-3.5-turbo-0125",
        model_tier=ModelTier.STANDARD,
        api_key_env="OPENAI_API_KEY",
        max_tokens=4096,
        context_window=16384,
        input_cost_per_1k=0.0005,
        output_cost_per_1k=0.0015,
        capabilities=["conversation", "analysis", "code"]
    ),
    
    # Anthropic 模型
    "claude-3-opus": ModelConfig(
        provider=ModelProvider.ANTHROPIC,
        model_name="claude-3-opus-20240229",
        model_tier=ModelTier.FLAGSHIP,
        api_key_env="ANTHROPIC_API_KEY",
        max_tokens=4096,
        context_window=200000,
        input_cost_per_1k=0.015,
        output_cost_per_1k=0.075,
        capabilities=["reasoning", "analysis", "creative", "long_context"]
    ),
    "claude-3": ModelConfig(
        provider=ModelProvider.ANTHROPIC,
        model_name="claude-3-sonnet-20240229",
        model_tier=ModelTier.STANDARD,
        api_key_env="ANTHROPIC_API_KEY",
        max_tokens=4096,
        context_window=200000,
        input_cost_per_1k=0.003,
        output_cost_per_1k=0.015,
        capabilities=["reasoning", "analysis", "creative", "long_context"]
    ),
    "claude-3-haiku": ModelConfig(
        provider=ModelProvider.ANTHROPIC,
        model_name="claude-3-haiku-20240307",
        model_tier=ModelTier.LITE,
        api_key_env="ANTHROPIC_API_KEY",
        max_tokens=4096,
        context_window=200000,
        input_cost_per_1k=0.00025,
        output_cost_per_1k=0.00125,
        capabilities=["conversation", "fast"]
    ),
    
    # 通义千问
    "qwen-max": ModelConfig(
        provider=ModelProvider.QWEN,
        model_name="qwen-max",
        model_tier=ModelTier.FLAGSHIP,
        api_key_env="DASHSCOPE_API_KEY",
        max_tokens=4096,
        context_window=8192,
        input_cost_per_1k=0.002,
        output_cost_per_1k=0.006,
        capabilities=["reasoning", "chinese", "analysis"]
    ),
    "qwen-plus": ModelConfig(
        provider=ModelProvider.QWEN,
        model_name="qwen-plus",
        model_tier=ModelTier.STANDARD,
        api_key_env="DASHSCOPE_API_KEY",
        max_tokens=4096,
        context_window=8192,
        input_cost_per_1k=0.0004,
        output_cost_per_1k=0.0012,
        capabilities=["conversation", "chinese"]
    ),
    "qwen-turbo": ModelConfig(
        provider=ModelProvider.QWEN,
        model_name="qwen-turbo",
        model_tier=ModelTier.LITE,
        api_key_env="DASHSCOPE_API_KEY",
        max_tokens=4096,
        context_window=8192,
        input_cost_per_1k=0.0002,
        output_cost_per_1k=0.0006,
        capabilities=["conversation", "chinese", "fast"]
    ),
    
    # 智谱GLM
    "glm-4": ModelConfig(
        provider=ModelProvider.GLM,
        model_name="glm-4",
        model_tier=ModelTier.FLAGSHIP,
        api_key_env="ZHIPU_API_KEY",
        max_tokens=4096,
        context_window=128000,
        input_cost_per_1k=0.001,
        output_cost_per_1k=0.001,
        capabilities=["reasoning", "chinese", "analysis"]
    ),
    "glm-3-turbo": ModelConfig(
        provider=ModelProvider.GLM,
        model_name="glm-3-turbo",
        model_tier=ModelTier.STANDARD,
        api_key_env="ZHIPU_API_KEY",
        max_tokens=4096,
        context_window=8192,
        input_cost_per_1k=0.0001,
        output_cost_per_1k=0.0001,
        capabilities=["conversation", "chinese", "fast"]
    ),
    
    # DeepSeek
    "deepseek": ModelConfig(
        provider=ModelProvider.DEEPSEEK,
        model_name="deepseek-chat",
        model_tier=ModelTier.STANDARD,
        api_key_env="DEEPSEEK_API_KEY",
        base_url="https://api.deepseek.com/v1",
        max_tokens=4096,
        context_window=32768,
        input_cost_per_1k=0.0001,
        output_cost_per_1k=0.0002,
        capabilities=["reasoning", "code", "chinese"]
    )
}


def get_model_config(model_key: str) -> Optional[ModelConfig]:
    """获取模型配置"""
    return SUPPORTED_MODELS.get(model_key)


def get_active_model_config() -> ModelConfig:
    """获取当前激活的模型配置（从settings读取）"""
    from config.settings import settings
    
    provider = settings.DEFAULT_PROVIDER.lower()
    model_name = settings.DEFAULT_MODEL
    
    # 检查是否在预设模型中
    if model_name in SUPPORTED_MODELS:
        return SUPPORTED_MODELS[model_name]
    
    # 动态创建模型配置
    provider_map = {
        "openai": (ModelProvider.OPENAI, settings.OPENAI_API_KEY, settings.OPENAI_BASE_URL),
        "anthropic": (ModelProvider.ANTHROPIC, settings.ANTHROPIC_API_KEY, settings.ANTHROPIC_BASE_URL),
        "qwen": (ModelProvider.QWEN, settings.DASHSCOPE_API_KEY, None),
        "zhipu": (ModelProvider.GLM, settings.ZHIPU_API_KEY, None),
        "deepseek": (ModelProvider.DEEPSEEK, settings.DEEPSEEK_API_KEY, settings.DEEPSEEK_BASE_URL),
    }
    
    if provider in provider_map:
        prov, api_key, base_url = provider_map[provider]
        return ModelConfig(
            provider=prov,
            model_name=model_name,
            api_key_env="",  # 直接使用settings中的key
            base_url=base_url,
            max_tokens=settings.DEFAULT_MAX_TOKENS,
            temperature=settings.DEFAULT_TEMPERATURE,
            top_p=settings.DEFAULT_TOP_P,
        )
    
    # 默认返回第一个可用模型
    return list(SUPPORTED_MODELS.values())[0] if SUPPORTED_MODELS else None


def get_available_models() -> List[str]:
    """获取可用的模型列表（基于API Key）"""
    import os
    available = []
    for key, config in SUPPORTED_MODELS.items():
        if os.getenv(config.api_key_env):
            available.append(key)
    return available


def get_models_by_provider(provider: ModelProvider) -> List[str]:
    """按提供商获取模型"""
    return [
        key for key, config in SUPPORTED_MODELS.items()
        if config.provider == provider
    ]


def get_models_by_tier(tier: ModelTier) -> List[str]:
    """按层级获取模型"""
    return [
        key for key, config in SUPPORTED_MODELS.items()
        if config.model_tier == tier
    ]


def get_recommended_model(
    task_type: str = "general",
    prefer_provider: ModelProvider = None
) -> str:
    """获取推荐模型"""
    available = get_available_models()
    
    if not available:
        return None
    
    # 按任务类型排序
    task_preferences = {
        "complex": ["gpt-4", "claude-3-opus", "glm-4", "qwen-max"],
        "creative": ["claude-3-opus", "gpt-4", "claude-3"],
        "analysis": ["gpt-4", "claude-3", "glm-4"],
        "chinese": ["qwen-max", "glm-4", "deepseek"],
        "fast": ["gpt-3.5-turbo", "claude-3-haiku", "qwen-turbo"],
        "general": ["gpt-3.5", "claude-3", "qwen-plus"]
    }
    
    preferred = task_preferences.get(task_type, task_preferences["general"])
    
    # 如果指定提供商，优先选择该提供商
    if prefer_provider:
        provider_models = get_models_by_provider(prefer_provider)
        for model in preferred:
            if model in provider_models and model in available:
                return model
    
    # 否则按任务偏好选择
    for model in preferred:
        if model in available:
            return model
    
    # 返回任意可用模型
    return available[0]


def estimate_conversation_cost(
    model_key: str,
    input_tokens: int,
    output_tokens: int
) -> Dict:
    """估算对话成本"""
    config = get_model_config(model_key)
    if not config:
        return {"error": "Unknown model"}
    
    cost = config.estimate_cost(input_tokens, output_tokens)
    
    return {
        "model": model_key,
        "provider": config.provider.value,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": input_tokens + output_tokens,
        "estimated_cost_usd": round(cost, 6)
    }


def get_model_comparison() -> List[Dict]:
    """获取模型对比信息"""
    comparison = []
    
    for key, config in SUPPORTED_MODELS.items():
        comparison.append({
            "model_key": key,
            "provider": config.provider.value,
            "tier": config.model_tier.value,
            "context_window": config.context_window,
            "input_cost": config.input_cost_per_1k,
            "output_cost": config.output_cost_per_1k,
            "capabilities": config.capabilities
        })
    
    return comparison
