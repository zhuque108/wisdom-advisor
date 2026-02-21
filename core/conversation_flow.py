"""
对话流程引擎
管理完整的决策对话流程和状态机
"""
from typing import Dict, List, Optional, Callable, Any
from enum import Enum
from datetime import datetime
from dataclasses import dataclass, field
import re


class ConversationState(Enum):
    """对话状态"""
    INIT = "init"                     # 初始化
    GREETING = "greeting"             # 问候
    CLARIFYING = "clarifying"         # 问题澄清
    ANALYZING = "analyzing"           # 分析中
    DEEP_DIVE = "deep_dive"          # 深度探讨
    SYNTHESIZING = "synthesizing"     # 综合建议
    FOLLOW_UP = "follow_up"           # 追问跟进
    CLOSING = "closing"               # 收尾总结
    FEEDBACK = "feedback"             # 收集反馈


class DecisionPhase(Enum):
    """决策阶段"""
    EXPLORATION = "exploration"       # 探索期
    EVALUATION = "evaluation"         # 评估期
    COMMITMENT = "commitment"         # 承诺期
    REVIEW = "review"                 # 复盘期


@dataclass
class ConversationContext:
    """对话上下文"""
    user_id: str
    state: ConversationState = ConversationState.INIT
    decision_phase: DecisionPhase = DecisionPhase.EXPLORATION
    
    # 当前问题
    current_question: str = ""
    question_clarified: bool = False
    
    # 分析进度
    analysis_depth: int = 0
    perspectives_covered: List[str] = field(default_factory=list)
    
    # 决策信息
    decision_type: str = "general"
    options_identified: List[str] = field(default_factory=list)
    criteria: List[str] = field(default_factory=list)
    constraints: List[str] = field(default_factory=list)
    
    # 角色状态
    current_role: Optional[str] = None
    role_analyses: Dict[str, str] = field(default_factory=dict)
    
    # 历史记录
    message_count: int = 0
    key_insights: List[str] = field(default_factory=list)
    
    # 时间戳
    started_at: datetime = field(default_factory=datetime.now)
    last_activity: datetime = field(default_factory=datetime.now)


class ConversationFlowEngine:
    """对话流程引擎"""
    
    def __init__(self):
        self.state_handlers: Dict[ConversationState, Callable] = {
            ConversationState.INIT: self._handle_init,
            ConversationState.GREETING: self._handle_greeting,
            ConversationState.CLARIFYING: self._handle_clarifying,
            ConversationState.ANALYZING: self._handle_analyzing,
            ConversationState.DEEP_DIVE: self._handle_deep_dive,
            ConversationState.SYNTHESIZING: self._handle_synthesizing,
            ConversationState.FOLLOW_UP: self._handle_follow_up,
            ConversationState.CLOSING: self._handle_closing,
            ConversationState.FEEDBACK: self._handle_feedback
        }
        
        # 状态转换规则
        self.transitions: Dict[ConversationState, List[ConversationState]] = {
            ConversationState.INIT: [ConversationState.GREETING],
            ConversationState.GREETING: [ConversationState.CLARIFYING, ConversationState.ANALYZING],
            ConversationState.CLARIFYING: [ConversationState.ANALYZING, ConversationState.CLARIFYING],
            ConversationState.ANALYZING: [ConversationState.DEEP_DIVE, ConversationState.SYNTHESIZING, ConversationState.FOLLOW_UP],
            ConversationState.DEEP_DIVE: [ConversationState.ANALYZING, ConversationState.SYNTHESIZING],
            ConversationState.SYNTHESIZING: [ConversationState.FOLLOW_UP, ConversationState.CLOSING],
            ConversationState.FOLLOW_UP: [ConversationState.ANALYZING, ConversationState.DEEP_DIVE, ConversationState.CLOSING],
            ConversationState.CLOSING: [ConversationState.FEEDBACK, ConversationState.GREETING],
            ConversationState.FEEDBACK: [ConversationState.GREETING, ConversationState.CLOSING]
        }
    
    def create_context(self, user_id: str) -> ConversationContext:
        """创建对话上下文"""
        return ConversationContext(user_id=user_id)
    
    def process_input(
        self,
        context: ConversationContext,
        user_input: str
    ) -> Dict[str, Any]:
        """处理用户输入"""
        context.last_activity = datetime.now()
        context.message_count += 1
        
        # 获取当前状态处理器
        handler = self.state_handlers.get(context.state)
        if not handler:
            handler = self._handle_analyzing  # 默认处理器
        
        # 执行处理
        result = handler(context, user_input)
        
        return result
    
    def _handle_init(
        self,
        context: ConversationContext,
        user_input: str
    ) -> Dict[str, Any]:
        """处理初始化状态"""
        context.state = ConversationState.GREETING
        return {
            "response": "你好！我是你的智囊团AI助手。今天有什么决策难题需要我们一起探讨？",
            "state": context.state,
            "actions": ["ask_question"]
        }
    
    def _handle_greeting(
        self,
        context: ConversationContext,
        user_input: str
    ) -> Dict[str, Any]:
        """处理问候状态"""
        context.current_question = user_input
        
        # 检测是否需要澄清
        needs_clarification = self._needs_clarification(user_input)
        
        if needs_clarification:
            context.state = ConversationState.CLARIFYING
            return {
                "response": f"我理解你想讨论关于「{user_input[:50]}」的问题。能具体说说你的困惑在哪里吗？",
                "state": context.state,
                "actions": ["clarify"]
            }
        else:
            context.state = ConversationState.ANALYZING
            context.question_clarified = True
            return {
                "response": f"好的，让我们来分析这个问题。",
                "state": context.state,
                "actions": ["analyze"],
                "decision_type": self._classify_decision(user_input)
            }
    
    def _handle_clarifying(
        self,
        context: ConversationContext,
        user_input: str
    ) -> Dict[str, Any]:
        """处理澄清状态"""
        # 合并澄清信息
        context.current_question = f"{context.current_question} | 澄清: {user_input}"
        
        # 提取关键信息
        self._extract_decision_info(context, user_input)
        
        # 判断是否足够清晰
        if context.options_identified or context.criteria:
            context.question_clarified = True
            context.state = ConversationState.ANALYZING
            return {
                "response": "明白了，让我来帮你分析。",
                "state": context.state,
                "actions": ["analyze"],
                "options": context.options_identified,
                "criteria": context.criteria
            }
        else:
            # 继续澄清
            return {
                "response": "你能告诉我：1) 有哪些选项在考虑中？2) 你最看重什么？",
                "state": context.state,
                "actions": ["clarify"]
            }
    
    def _handle_analyzing(
        self,
        context: ConversationContext,
        user_input: str
    ) -> Dict[str, Any]:
        """处理分析状态"""
        context.analysis_depth += 1
        
        # 提取更多信息
        self._extract_decision_info(context, user_input)
        
        # 判断下一步
        if context.analysis_depth >= 3:
            context.state = ConversationState.SYNTHESIZING
            return {
                "response": "我们已经探讨了多个角度，让我来综合一下...",
                "state": context.state,
                "actions": ["synthesize"]
            }
        elif "?" in user_input or "深入" in user_input:
            context.state = ConversationState.DEEP_DIVE
            return {
                "response": "好的，让我们更深入地探讨这个问题。",
                "state": context.state,
                "actions": ["deep_dive"]
            }
        else:
            return {
                "response": "这是一个很好的视角。还有其他方面需要考虑吗？",
                "state": context.state,
                "actions": ["continue_analysis"]
            }
    
    def _handle_deep_dive(
        self,
        context: ConversationContext,
        user_input: str
    ) -> Dict[str, Any]:
        """处理深度探讨状态"""
        # 记录洞见
        if len(user_input) > 20:
            context.key_insights.append(user_input[:100])
        
        context.state = ConversationState.ANALYZING
        return {
            "response": "这个深层问题很有价值。让我从另一个角度补充...",
            "state": context.state,
            "actions": ["continue_analysis"]
        }
    
    def _handle_synthesizing(
        self,
        context: ConversationContext,
        user_input: str
    ) -> Dict[str, Any]:
        """处理综合建议状态"""
        context.state = ConversationState.FOLLOW_UP
        return {
            "response": "基于以上分析，我的综合建议是...你对这个建议有什么想法？",
            "state": context.state,
            "actions": ["follow_up"],
            "synthesis": self._generate_synthesis(context)
        }
    
    def _handle_follow_up(
        self,
        context: ConversationContext,
        user_input: str
    ) -> Dict[str, Any]:
        """处理追问跟进状态"""
        # 判断是否继续探讨
        if "谢谢" in user_input or "好的" in user_input:
            context.state = ConversationState.CLOSING
            return {
                "response": "很高兴能帮到你！如果需要记录这个决策，随时告诉我。",
                "state": context.state,
                "actions": ["close"]
            }
        elif "但是" in user_input or "可是" in user_input or "?" in user_input:
            context.state = ConversationState.ANALYZING
            return {
                "response": "好问题，让我们进一步分析这个顾虑...",
                "state": context.state,
                "actions": ["analyze"]
            }
        else:
            context.state = ConversationState.CLOSING
            return {
                "response": "如果还有其他问题，随时来找我。",
                "state": context.state,
                "actions": ["close"]
            }
    
    def _handle_closing(
        self,
        context: ConversationContext,
        user_input: str
    ) -> Dict[str, Any]:
        """处理收尾状态"""
        context.state = ConversationState.FEEDBACK
        return {
            "response": "今天的讨论很有价值。你觉得这个分析对你有帮助吗？",
            "state": context.state,
            "actions": ["feedback"]
        }
    
    def _handle_feedback(
        self,
        context: ConversationContext,
        user_input: str
    ) -> Dict[str, Any]:
        """处理反馈状态"""
        # 记录反馈
        feedback_positive = any(word in user_input for word in ["有", "是", "好", "谢谢"])
        
        # 重置状态
        context.state = ConversationState.GREETING
        context.current_question = ""
        context.question_clarified = False
        context.analysis_depth = 0
        
        return {
            "response": "感谢你的反馈！期待下次继续探讨。",
            "state": context.state,
            "actions": ["reset"],
            "feedback": "positive" if feedback_positive else "neutral"
        }
    
    # ==================== 辅助方法 ====================
    
    def _needs_clarification(self, text: str) -> bool:
        """判断是否需要澄清"""
        # 短文本通常需要澄清
        if len(text) < 15:
            return True
        
        # 缺乏决策关键词
        decision_keywords = ["还是", "或者", "选择", "决定", "应该", "怎么", "是否"]
        if not any(kw in text for kw in decision_keywords):
            return True
        
        return False
    
    def _classify_decision(self, text: str) -> str:
        """分类决策类型"""
        type_keywords = {
            "career": ["工作", "职业", "跳槽", "升职", "转行", "求职", "offer"],
            "relationship": ["关系", "朋友", "家人", "伴侣", "沟通", "冲突", "感情"],
            "financial": ["投资", "理财", "消费", "储蓄", "买房", "贷款", "股票"],
            "life": ["人生", "规划", "目标", "梦想", "意义", "价值", "方向"],
            "learning": ["学习", "技能", "课程", "培训", "提升", "成长", "考研"],
        }
        
        for dtype, keywords in type_keywords.items():
            if any(kw in text for kw in keywords):
                return dtype
        
        return "general"
    
    def _extract_decision_info(self, context: ConversationContext, text: str):
        """提取决策信息"""
        # 提取选项
        if "还是" in text:
            parts = re.split(r'还是|或者', text)
            for part in parts:
                part = part.strip()
                if part and part not in context.options_identified:
                    context.options_identified.append(part)
        
        # 提取标准
        criteria_keywords = ['看重', '关注', '重要', '优先考虑', '在乎']
        for keyword in criteria_keywords:
            if keyword in text:
                match = re.search(f'{keyword}(.{{2,20}}?)(?:，|,|。|$)', text)
                if match:
                    criterion = match.group(1).strip()
                    if criterion and criterion not in context.criteria:
                        context.criteria.append(criterion)
        
        # 提取约束
        constraint_keywords = ['必须', '不能', '限制', '只有', '只有']
        for keyword in constraint_keywords:
            if keyword in text:
                match = re.search(f'{keyword}(.{{2,20}}?)(?:，|,|。|$)', text)
                if match:
                    constraint = match.group(1).strip()
                    if constraint and constraint not in context.constraints:
                        context.constraints.append(constraint)
    
    def _generate_synthesis(self, context: ConversationContext) -> str:
        """生成综合建议"""
        synthesis = []
        
        if context.options_identified:
            synthesis.append(f"考虑选项: {', '.join(context.options_identified[:3])}")
        
        if context.criteria:
            synthesis.append(f"核心标准: {', '.join(context.criteria[:3])}")
        
        if context.key_insights:
            synthesis.append(f"关键洞见: {context.key_insights[-1]}")
        
        return " | ".join(synthesis) if synthesis else "基于综合分析"
    
    # ==================== 流程控制 ====================
    
    def can_transition_to(
        self,
        context: ConversationContext,
        target_state: ConversationState
    ) -> bool:
        """检查是否可以转换到目标状态"""
        allowed = self.transitions.get(context.state, [])
        return target_state in allowed
    
    def force_transition(
        self,
        context: ConversationContext,
        target_state: ConversationState
    ) -> bool:
        """强制状态转换"""
        if target_state in ConversationState:
            context.state = target_state
            return True
        return False
    
    def get_state_prompt(self, context: ConversationContext) -> str:
        """获取当前状态的提示词"""
        state_prompts = {
            ConversationState.INIT: "正在初始化对话...",
            ConversationState.GREETING: "请描述你想要讨论的决策问题",
            ConversationState.CLARIFYING: "请提供更多细节，帮助我更好地理解问题",
            ConversationState.ANALYZING: "正在多角度分析问题",
            ConversationState.DEEP_DIVE: "正在深入探讨核心问题",
            ConversationState.SYNTHESIZING: "正在综合各方观点",
            ConversationState.FOLLOW_UP: "请问还有什么疑问吗？",
            ConversationState.CLOSING: "对话即将结束",
            ConversationState.FEEDBACK: "请提供反馈"
        }
        return state_prompts.get(context.state, "")
    
    def get_context_summary(self, context: ConversationContext) -> Dict:
        """获取上下文摘要"""
        return {
            "state": context.state.value,
            "decision_phase": context.decision_phase.value,
            "message_count": context.message_count,
            "analysis_depth": context.analysis_depth,
            "options": context.options_identified,
            "criteria": context.criteria,
            "constraints": context.constraints,
            "key_insights": context.key_insights[-5:] if context.key_insights else [],
            "duration_seconds": (datetime.now() - context.started_at).seconds
        }
