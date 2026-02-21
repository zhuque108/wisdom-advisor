"""
决策历史管理
"""
from typing import Dict, List, Optional
from datetime import datetime
from pydantic import BaseModel, Field
from enum import Enum


class DecisionStatus(Enum):
    """决策状态"""
    PENDING = "pending"      # 待决策
    DECIDED = "decided"      # 已决策
    EXECUTING = "executing"  # 执行中
    COMPLETED = "completed"  # 已完成
    ABANDONED = "abandoned"  # 已放弃


class DecisionOutcome(Enum):
    """决策结果"""
    SUCCESS = "success"      # 成功
    PARTIAL = "partial"      # 部分成功
    FAILURE = "failure"      # 失败
    UNKNOWN = "unknown"      # 未知


class DecisionRecord(BaseModel):
    """决策记录模型"""
    decision_id: str
    user_id: str
    
    # 决策内容
    title: str
    description: str
    decision_type: str
    
    # 选项
    options: List[str] = Field(default_factory=list)
    selected_option: Optional[str] = None
    
    # 分析过程
    analysis: Dict = Field(default_factory=dict)
    considerations: List[str] = Field(default_factory=list)
    
    # 决策依据
    criteria: Dict[str, float] = Field(default_factory=dict)
    reasoning: Optional[str] = None
    
    # 结果追踪
    status: DecisionStatus = DecisionStatus.PENDING
    outcome: Optional[DecisionOutcome] = None
    lessons_learned: List[str] = Field(default_factory=list)
    
    # 时间记录
    created_at: datetime = Field(default_factory=datetime.now)
    decided_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    class Config:
        use_enum_values = True
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return self.model_dump(mode='json')


class DecisionHistoryManager:
    """决策历史管理器"""
    
    def __init__(self, user_id: str):
        self.user_id = user_id
        self.decisions: List[DecisionRecord] = []
    
    def create_decision(
        self,
        title: str,
        description: str,
        decision_type: str,
        options: List[str]
    ) -> DecisionRecord:
        """创建决策记录"""
        decision = DecisionRecord(
            decision_id=f"{self.user_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}",
            user_id=self.user_id,
            title=title,
            description=description,
            decision_type=decision_type,
            options=options
        )
        self.decisions.append(decision)
        return decision
    
    def record_decision(
        self,
        decision_id: str,
        selected_option: str,
        reasoning: str
    ) -> Optional[DecisionRecord]:
        """记录决策结果"""
        for decision in self.decisions:
            if decision.decision_id == decision_id:
                decision.selected_option = selected_option
                decision.reasoning = reasoning
                decision.status = DecisionStatus.DECIDED
                decision.decided_at = datetime.now()
                return decision
        return None
    
    def update_status(
        self,
        decision_id: str,
        status: DecisionStatus,
        outcome: Optional[DecisionOutcome] = None
    ) -> Optional[DecisionRecord]:
        """更新决策状态"""
        for decision in self.decisions:
            if decision.decision_id == decision_id:
                decision.status = status
                if outcome:
                    decision.outcome = outcome
                if status == DecisionStatus.COMPLETED:
                    decision.completed_at = datetime.now()
                return decision
        return None
    
    def add_lesson_learned(
        self,
        decision_id: str,
        lesson: str
    ) -> Optional[DecisionRecord]:
        """添加经验教训"""
        for decision in self.decisions:
            if decision.decision_id == decision_id:
                decision.lessons_learned.append(lesson)
                return decision
        return None
    
    def get_decisions_by_type(self, decision_type: str) -> List[DecisionRecord]:
        """按类型获取决策"""
        return [d for d in self.decisions if d.decision_type == decision_type]
    
    def get_recent_decisions(self, limit: int = 10) -> List[DecisionRecord]:
        """获取最近决策"""
        return sorted(
            self.decisions,
            key=lambda x: x.created_at,
            reverse=True
        )[:limit]
    
    def get_success_rate(self) -> float:
        """计算决策成功率"""
        completed = [d for d in self.decisions if d.outcome]
        if not completed:
            return 0.0
        
        successes = sum(1 for d in completed if d.outcome == DecisionOutcome.SUCCESS)
        return successes / len(completed)
    
    def analyze_patterns(self) -> Dict:
        """分析决策模式"""
        if not self.decisions:
            return {}
        
        # 按类型统计
        type_counts = {}
        for decision in self.decisions:
            type_counts[decision.decision_type] = type_counts.get(decision.decision_type, 0) + 1
        
        # 分析决策风格
        analytical = sum(1 for d in self.decisions if d.analysis)
        total = len(self.decisions)
        
        return {
            "total_decisions": total,
            "by_type": type_counts,
            "analytical_ratio": analytical / total if total > 0 else 0,
            "success_rate": self.get_success_rate()
        }
