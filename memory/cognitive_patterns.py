"""
认知模式管理
"""
from typing import Dict, List, Optional
from datetime import datetime
from pydantic import BaseModel, Field


class CognitivePattern(BaseModel):
    """认知模式模型"""
    user_id: str
    pattern_type: str
    
    # 模式描述
    description: str
    
    # 行为特征
    behaviors: List[str] = Field(default_factory=list)
    
    # 触发条件
    triggers: List[str] = Field(default_factory=list)
    
    # 频率统计
    frequency: int = 0
    last_occurred: Optional[datetime] = None
    
    # 强度 (0-1)
    strength: float = 0.5
    
    # 元数据
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return self.model_dump(mode='json')


class CognitivePatternType:
    """认知模式类型"""
    THINKING_STYLE = "thinking_style"        # 思维风格
    DECISION_BIAS = "decision_bias"          # 决策偏差
    PROBLEM_SOLVING = "problem_solving"      # 问题解决方式
    LEARNING_PREFERENCE = "learning_preference"  # 学习偏好
    RISK_ATTITUDE = "risk_attitude"          # 风险态度
    EMOTIONAL_PATTERN = "emotional_pattern"  # 情绪模式


class CognitivePatternManager:
    """认知模式管理器"""
    
    def __init__(self, user_id: str):
        self.user_id = user_id
        self.patterns: Dict[str, CognitivePattern] = {}
    
    def record_pattern(
        self,
        pattern_type: str,
        description: str,
        behaviors: List[str],
        triggers: List[str]
    ) -> CognitivePattern:
        """记录认知模式"""
        pattern = CognitivePattern(
            user_id=self.user_id,
            pattern_type=pattern_type,
            description=description,
            behaviors=behaviors,
            triggers=triggers
        )
        
        # 如果模式已存在,更新频率
        if pattern_type in self.patterns:
            existing = self.patterns[pattern_type]
            existing.frequency += 1
            existing.last_occurred = datetime.now()
            existing.strength = min(existing.strength + 0.1, 1.0)
            existing.updated_at = datetime.now()
            return existing
        
        pattern.frequency = 1
        pattern.last_occurred = datetime.now()
        self.patterns[pattern_type] = pattern
        return pattern
    
    def get_pattern(self, pattern_type: str) -> Optional[CognitivePattern]:
        """获取特定模式"""
        return self.patterns.get(pattern_type)
    
    def get_all_patterns(self) -> List[CognitivePattern]:
        """获取所有模式"""
        return list(self.patterns.values())
    
    def get_dominant_patterns(self, top_k: int = 3) -> List[CognitivePattern]:
        """获取主导模式"""
        sorted_patterns = sorted(
            self.patterns.values(),
            key=lambda x: x.strength,
            reverse=True
        )
        return sorted_patterns[:top_k]
    
    def analyze_thinking_style(self) -> Dict:
        """分析思维风格"""
        thinking_patterns = [
            p for p in self.patterns.values()
            if p.pattern_type == CognitivePatternType.THINKING_STYLE
        ]
        
        if not thinking_patterns:
            return {"style": "未知", "confidence": 0}
        
        dominant = max(thinking_patterns, key=lambda x: x.strength)
        return {
            "style": dominant.description,
            "confidence": dominant.strength,
            "behaviors": dominant.behaviors
        }
    
    def identify_biases(self) -> List[Dict]:
        """识别决策偏差"""
        bias_patterns = [
            p for p in self.patterns.values()
            if p.pattern_type == CognitivePatternType.DECISION_BIAS
        ]
        
        return [
            {
                "bias": p.description,
                "frequency": p.frequency,
                "triggers": p.triggers
            }
            for p in bias_patterns
        ]
    
    def get_pattern_summary(self) -> str:
        """获取模式摘要"""
        if not self.patterns:
            return "认知模式尚未明确"
        
        dominant = self.get_dominant_patterns(top_k=3)
        summary_parts = [f"{p.pattern_type}: {p.description}" for p in dominant]
        return " | ".join(summary_parts)
    
    def suggest_improvements(self) -> List[str]:
        """建议改进方向"""
        suggestions = []
        
        # 检查决策偏差
        biases = self.identify_biases()
        if biases:
            suggestions.append(f"注意到{len(biases)}种决策偏差,建议在决策时保持觉察")
        
        # 检查思维风格多样性
        thinking_styles = [
            p for p in self.patterns.values()
            if p.pattern_type == CognitivePatternType.THINKING_STYLE
        ]
        if len(thinking_styles) < 3:
            suggestions.append("建议拓展思维模式,尝试不同的思考方式")
        
        return suggestions
