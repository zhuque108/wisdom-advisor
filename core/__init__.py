"""
核心模块
"""
from core.advisor import WisdomAdvisor
from core.llm_client import LLMClient, TokenMonitor, ModelRouter
from core.memory_system import WisdomMemorySystem, MemoryCube
from core.decision_engine import (
    DecisionEngine, 
    DecisionType, 
    DecisionContext, 
    DecisionComplexity,
    ThinkingModel,
    AnalysisResult
)
from core.role_manager import (
    RoleManager, 
    AdvisorRole, 
    RoleProfile, 
    ROLE_PROFILES,
    parse_role_name
)
from core.conversation_flow import (
    ConversationFlowEngine,
    ConversationContext,
    ConversationState,
    DecisionPhase
)

__all__ = [
    # 主类
    "WisdomAdvisor",
    # LLM客户端
    "LLMClient",
    "TokenMonitor",
    "ModelRouter",
    # 记忆系统
    "WisdomMemorySystem",
    "MemoryCube",
    # 决策引擎
    "DecisionEngine",
    "DecisionType",
    "DecisionContext",
    "DecisionComplexity",
    "ThinkingModel",
    "AnalysisResult",
    # 角色管理
    "RoleManager",
    "AdvisorRole",
    "RoleProfile",
    "ROLE_PROFILES",
    "parse_role_name",
    # 对话流程
    "ConversationFlowEngine",
    "ConversationContext",
    "ConversationState",
    "DecisionPhase",
]
