"""
偏好学习系统
记录用户决策模式和建议接受度，实现个性化权重调整
"""
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from pydantic import BaseModel, Field
from enum import Enum
from collections import defaultdict
import math


class PreferenceCategory(Enum):
    """偏好类别"""
    DECISION_STYLE = "decision_style"      # 决策风格
    RISK_TOLERANCE = "risk_tolerance"      # 风险偏好
    TIME_HORIZON = "time_horizon"          # 时间偏好
    INFORMATION_DEPTH = "information_depth"  # 信息深度偏好
    FEEDBACK_STYLE = "feedback_style"      # 反馈风格偏好
    ROLE_PREFERENCE = "role_preference"    # 角色偏好
    TOPIC_INTEREST = "topic_interest"      # 主题兴趣


class FeedbackType(Enum):
    """反馈类型"""
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"
    CORRECTION = "correction"


class PreferenceRecord(BaseModel):
    """偏好记录"""
    record_id: str
    user_id: str
    
    # 偏好信息
    category: PreferenceCategory
    preference_key: str
    preference_value: float  # 0-1的偏好强度
    
    # 证据
    evidence_count: int = 1  # 证据数量
    confidence: float = 0.5  # 置信度
    
    # 时间
    first_observed: datetime = Field(default_factory=datetime.now)
    last_observed: datetime = Field(default_factory=datetime.now)
    
    class Config:
        use_enum_values = True
    
    def to_dict(self) -> Dict:
        return self.model_dump(mode='json')
    
    def reinforce(self, delta: float = 0.1):
        """强化偏好"""
        self.evidence_count += 1
        self.last_observed = datetime.now()
        # 增加置信度
        self.confidence = min(1.0, self.confidence + delta)
    
    def weaken(self, delta: float = 0.1):
        """弱化偏好"""
        self.last_observed = datetime.now()
        self.confidence = max(0.0, self.confidence - delta)


class RoleUsageStats(BaseModel):
    """角色使用统计"""
    role_name: str
    usage_count: int = 0
    positive_feedback: int = 0
    negative_feedback: int = 0
    avg_session_length: float = 0.0
    
    @property
    def satisfaction_rate(self) -> float:
        """满意度"""
        total = self.positive_feedback + self.negative_feedback
        if total == 0:
            return 0.5
        return self.positive_feedback / total


class PreferenceLearning:
    """偏好学习系统"""
    
    def __init__(self, user_id: str):
        self.user_id = user_id
        self.preferences: Dict[str, PreferenceRecord] = {}  # key: category:key
        self.role_stats: Dict[str, RoleUsageStats] = {}
        self.feedback_history: List[Dict] = []
        
        # 学习参数
        self.learning_rate = 0.1
        self.decay_rate = 0.05
        self.min_confidence = 0.3
    
    # ==================== 偏好记录 ====================
    
    def record_preference(
        self,
        category: PreferenceCategory,
        key: str,
        value: float,
        evidence_weight: float = 1.0
    ):
        """记录偏好"""
        pref_key = f"{category.value}:{key}"
        
        if pref_key in self.preferences:
            # 更新现有偏好
            pref = self.preferences[pref_key]
            # 加权平均更新偏好值
            old_weight = pref.evidence_count
            new_value = (pref.preference_value * old_weight + value * evidence_weight) / (old_weight + evidence_weight)
            pref.preference_value = new_value
            pref.reinforce(self.learning_rate * evidence_weight)
        else:
            # 创建新偏好
            pref = PreferenceRecord(
                record_id=f"pref_{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
                user_id=self.user_id,
                category=category,
                preference_key=key,
                preference_value=value,
                confidence=evidence_weight * 0.5
            )
            self.preferences[pref_key] = pref
    
    def get_preference(
        self,
        category: PreferenceCategory,
        key: str,
        default: float = 0.5
    ) -> float:
        """获取偏好值"""
        pref_key = f"{category.value}:{key}"
        if pref_key in self.preferences:
            pref = self.preferences[pref_key]
            # 综合偏好值和置信度
            return pref.preference_value * pref.confidence + default * (1 - pref.confidence)
        return default
    
    def get_category_preferences(
        self,
        category: PreferenceCategory
    ) -> Dict[str, Tuple[float, float]]:
        """获取某类别所有偏好"""
        result = {}
        prefix = f"{category.value}:"
        for key, pref in self.preferences.items():
            if key.startswith(prefix):
                actual_key = pref.preference_key
                result[actual_key] = (pref.preference_value, pref.confidence)
        return result
    
    # ==================== 角色偏好 ====================
    
    def record_role_usage(self, role_name: str):
        """记录角色使用"""
        if role_name not in self.role_stats:
            self.role_stats[role_name] = RoleUsageStats(role_name=role_name)
        
        self.role_stats[role_name].usage_count += 1
    
    def record_role_feedback(
        self,
        role_name: str,
        feedback_type: FeedbackType,
        session_length: float = 0.0
    ):
        """记录角色反馈"""
        if role_name not in self.role_stats:
            self.role_stats[role_name] = RoleUsageStats(role_name=role_name)
        
        stats = self.role_stats[role_name]
        
        if feedback_type == FeedbackType.POSITIVE:
            stats.positive_feedback += 1
        elif feedback_type == FeedbackType.NEGATIVE:
            stats.negative_feedback += 1
        
        # 更新平均会话长度
        if session_length > 0:
            stats.avg_session_length = (
                (stats.avg_session_length * (stats.usage_count - 1) + session_length)
                / stats.usage_count
            )
    
    def get_recommended_roles(self, top_k: int = 3) -> List[Tuple[str, float]]:
        """获取推荐角色"""
        scored_roles = []
        
        for role_name, stats in self.role_stats.items():
            # 综合评分：使用频率 + 满意度
            usage_score = min(stats.usage_count / 10, 1.0)
            satisfaction = stats.satisfaction_rate
            score = usage_score * 0.4 + satisfaction * 0.6
            scored_roles.append((role_name, score))
        
        scored_roles.sort(key=lambda x: x[1], reverse=True)
        return scored_roles[:top_k]
    
    # ==================== 反馈处理 ====================
    
    def process_feedback(
        self,
        feedback_type: FeedbackType,
        context: Dict,
        correction: Optional[str] = None
    ):
        """处理用户反馈"""
        feedback_record = {
            "timestamp": datetime.now().isoformat(),
            "type": feedback_type.value,
            "context": context
        }
        
        if correction:
            feedback_record["correction"] = correction
        
        self.feedback_history.append(feedback_record)
        
        # 根据反馈调整偏好
        if feedback_type == FeedbackType.POSITIVE:
            # 强化相关偏好
            if "role" in context:
                self.record_role_feedback(context["role"], FeedbackType.POSITIVE)
            if "decision_style" in context:
                self.record_preference(
                    PreferenceCategory.DECISION_STYLE,
                    context["decision_style"],
                    0.8,
                    evidence_weight=1.2
                )
        
        elif feedback_type == FeedbackType.NEGATIVE:
            # 弱化相关偏好
            if "role" in context:
                self.record_role_feedback(context["role"], FeedbackType.NEGATIVE)
            if "decision_style" in context:
                pref_key = f"{PreferenceCategory.DECISION_STYLE.value}:{context['decision_style']}"
                if pref_key in self.preferences:
                    self.preferences[pref_key].weaken(self.learning_rate)
        
        elif feedback_type == FeedbackType.CORRECTION and correction:
            # 记录修正偏好
            self._process_correction(correction, context)
    
    def _process_correction(self, correction: str, context: Dict):
        """处理修正信息"""
        # 简单的修正解析
        # 例如："应该更注重数据分析" -> 偏好调整
        if "数据" in correction or "分析" in correction:
            self.record_preference(
                PreferenceCategory.INFORMATION_DEPTH,
                "analytical",
                0.8,
                evidence_weight=1.5
            )
        elif "直觉" in correction or "感觉" in correction:
            self.record_preference(
                PreferenceCategory.DECISION_STYLE,
                "intuitive",
                0.8,
                evidence_weight=1.5
            )
        elif "风险" in correction:
            if "更多" in correction or "更高" in correction:
                self.record_preference(
                    PreferenceCategory.RISK_TOLERANCE,
                    "level",
                    0.8,
                    evidence_weight=1.5
                )
            else:
                self.record_preference(
                    PreferenceCategory.RISK_TOLERANCE,
                    "level",
                    0.2,
                    evidence_weight=1.5
                )
    
    # ==================== 偏好衰减 ====================
    
    def apply_decay(self):
        """应用时间衰减"""
        now = datetime.now()
        for pref in self.preferences.values():
            # 计算时间衰减
            days_since_last = (now - pref.last_observed).days
            if days_since_last > 30:
                decay_factor = math.exp(-self.decay_rate * (days_since_last - 30))
                pref.confidence *= decay_factor
                
                # 低置信度偏好移除
                if pref.confidence < self.min_confidence:
                    del_key = f"{pref.category.value}:{pref.preference_key}"
                    if del_key in self.preferences:
                        del self.preferences[del_key]
    
    # ==================== 决策模式分析 ====================
    
    def analyze_decision_patterns(self) -> Dict:
        """分析决策模式"""
        patterns = {
            "dominant_style": None,
            "risk_profile": None,
            "preferred_roles": [],
            "topic_interests": []
        }
        
        # 决策风格
        style_prefs = self.get_category_preferences(PreferenceCategory.DECISION_STYLE)
        if style_prefs:
            dominant = max(style_prefs.items(), key=lambda x: x[1][0] * x[1][1])
            patterns["dominant_style"] = dominant[0]
        
        # 风险偏好
        risk_level = self.get_preference(PreferenceCategory.RISK_TOLERANCE, "level")
        if risk_level > 0.7:
            patterns["risk_profile"] = "高风险偏好"
        elif risk_level > 0.4:
            patterns["risk_profile"] = "中等风险偏好"
        else:
            patterns["risk_profile"] = "低风险偏好"
        
        # 推荐角色
        patterns["preferred_roles"] = self.get_recommended_roles()
        
        # 主题兴趣
        topic_prefs = self.get_category_preferences(PreferenceCategory.TOPIC_INTEREST)
        sorted_topics = sorted(
            topic_prefs.items(),
            key=lambda x: x[1][0] * x[1][1],
            reverse=True
        )[:5]
        patterns["topic_interests"] = [t[0] for t in sorted_topics]
        
        return patterns
    
    # ==================== 序列化 ====================
    
    def to_dict(self) -> Dict:
        """导出为字典"""
        return {
            "user_id": self.user_id,
            "preferences": {k: v.to_dict() for k, v in self.preferences.items()},
            "role_stats": {k: v.model_dump(mode='json') for k, v in self.role_stats.items()},
            "feedback_history": self.feedback_history[-100:]  # 保留最近100条
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'PreferenceLearning':
        """从字典导入"""
        system = cls(user_id=data["user_id"])
        
        for key, pdata in data.get("preferences", {}).items():
            system.preferences[key] = PreferenceRecord(**pdata)
        
        for role, stats in data.get("role_stats", {}).items():
            system.role_stats[role] = RoleUsageStats(**stats)
        
        system.feedback_history = data.get("feedback_history", [])
        
        return system
