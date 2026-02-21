"""
配置模块
"""
from config.settings import Settings, settings, get_settings, reload_settings
from config.llm_config import (
    ModelProvider,
    ModelTier,
    ModelConfig,
    SUPPORTED_MODELS,
    get_model_config,
    get_available_models,
    get_models_by_provider,
    get_models_by_tier,
    get_recommended_model,
    estimate_conversation_cost,
    get_model_comparison
)
from config.prompt_templates import (
    SYSTEM_PROMPT,
    ROLE_PROMPTS,
    DECISION_ANALYSIS_PROMPT,
    MEMORY_EXTRACTION_PROMPT,
    format_system_prompt,
    format_analysis_prompt
)

__all__ = [
    # 设置
    "Settings",
    "settings",
    "get_settings",
    "reload_settings",
    # 模型配置
    "ModelProvider",
    "ModelTier",
    "ModelConfig",
    "SUPPORTED_MODELS",
    "get_model_config",
    "get_available_models",
    "get_models_by_provider",
    "get_models_by_tier",
    "get_recommended_model",
    "estimate_conversation_cost",
    "get_model_comparison",
    # 提示词
    "SYSTEM_PROMPT",
    "ROLE_PROMPTS",
    "DECISION_ANALYSIS_PROMPT",
    "MEMORY_EXTRACTION_PROMPT",
    "format_system_prompt",
    "format_analysis_prompt",
]
