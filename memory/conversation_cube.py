"""
MemCube 3: 对话记忆库
存储关键洞见、思维火花、方法论沉淀
"""
from typing import Dict, List, Optional
from datetime import datetime
from pydantic import BaseModel, Field
from enum import Enum
import json


class InsightType(Enum):
    """洞见类型"""
    BREAKTHROUGH = "breakthrough"    # 突破性洞见
    PATTERN = "pattern"              # 模式识别
    METHOD = "method"                # 方法论
    REFLECTION = "reflection"        # 反思总结
    INSPIRATION = "inspiration"      # 灵感火花
    LESSON = "lesson"                # 经验教训


class InsightPriority(Enum):
    """洞见优先级"""
    CRITICAL = "critical"    # 关键洞见，永久保留
    HIGH = "high"           # 高价值洞见
    MEDIUM = "medium"       # 中等价值
    LOW = "low"             # 低价值，可清理


class ConversationInsight(BaseModel):
    """对话洞见模型"""
    insight_id: str
    user_id: str
    
    # 洞见内容
    title: str
    content: str
    insight_type: InsightType
    
    # 来源信息
    source_conversation_id: Optional[str] = None
    source_message: Optional[str] = None  # 原始触发消息
    
    # 上下文
    context: str = ""
    related_topics: List[str] = Field(default_factory=list)
    
    # 价值评估
    priority: InsightPriority = InsightPriority.MEDIUM
    usefulness_score: float = 0.5  # 0-1，实用性评分
    
    # 应用记录
    applied_count: int = 0
    last_applied: Optional[datetime] = None
    
    # 时间信息
    created_at: datetime = Field(default_factory=datetime.now)
    expires_at: Optional[datetime] = None  # 过期时间（低优先级）
    
    # 元数据
    tags: List[str] = Field(default_factory=list)
    
    class Config:
        use_enum_values = True
    
    def to_dict(self) -> Dict:
        # 使用 model_dump(mode='json') 自动转换 datetime 为 ISO 字符串
        return self.model_dump(mode='json')
    
    def mark_applied(self):
        """标记为已应用"""
        self.applied_count += 1
        self.last_applied = datetime.now()
        # 应用次数增加提升优先级
        if self.applied_count >= 5 and self.priority != InsightPriority.CRITICAL:
            self.priority = InsightPriority.HIGH


class ConversationCube:
    """对话记忆立方体 - MemCube 3"""
    
    def __init__(self, user_id: str):
        self.user_id = user_id
        self.insights: Dict[str, ConversationInsight] = {}
        self.topic_index: Dict[str, List[str]] = {}  # 主题索引
    
    def create_insight(
        self,
        title: str,
        content: str,
        insight_type: InsightType,
        source_message: str = "",
        context: str = "",
        related_topics: List[str] = None,
        priority: InsightPriority = InsightPriority.MEDIUM
    ) -> ConversationInsight:
        """创建新洞见"""
        insight = ConversationInsight(
            insight_id=f"insight_{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            user_id=self.user_id,
            title=title,
            content=content,
            insight_type=insight_type,
            source_message=source_message,
            context=context,
            related_topics=related_topics or [],
            priority=priority
        )
        
        # 设置过期时间（低优先级）
        if priority == InsightPriority.LOW:
            from datetime import timedelta
            insight.expires_at = datetime.now() + timedelta(days=90)
        
        self._add_insight(insight)
        return insight
    
    def _add_insight(self, insight: ConversationInsight):
        """添加洞见到索引"""
        self.insights[insight.insight_id] = insight
        
        # 更新主题索引
        for topic in insight.related_topics:
            if topic not in self.topic_index:
                self.topic_index[topic] = []
            self.topic_index[topic].append(insight.insight_id)
    
    def get_insight(self, insight_id: str) -> Optional[ConversationInsight]:
        """获取洞见"""
        return self.insights.get(insight_id)
    
    def get_insights_by_type(self, insight_type: InsightType) -> List[ConversationInsight]:
        """按类型获取洞见"""
        return [
            i for i in self.insights.values()
            if i.insight_type == insight_type
        ]
    
    def get_insights_by_topic(self, topic: str) -> List[ConversationInsight]:
        """按主题获取洞见"""
        insight_ids = self.topic_index.get(topic, [])
        return [self.insights[iid] for iid in insight_ids if iid in self.insights]
    
    def get_high_value_insights(self, limit: int = 10) -> List[ConversationInsight]:
        """获取高价值洞见"""
        sorted_insights = sorted(
            self.insights.values(),
            key=lambda x: (x.priority.value, x.usefulness_score, x.applied_count),
            reverse=True
        )
        return sorted_insights[:limit]
    
    def search_insights(self, query: str, limit: int = 5) -> List[ConversationInsight]:
        """搜索洞见"""
        query_lower = query.lower()
        results = []
        
        for insight in self.insights.values():
            score = 0
            # 标题匹配
            if query_lower in insight.title.lower():
                score += 3
            # 内容匹配
            if query_lower in insight.content.lower():
                score += 2
            # 主题匹配
            for topic in insight.related_topics:
                if query_lower in topic.lower():
                    score += 1
            
            if score > 0:
                results.append((insight, score))
        
        # 按分数排序
        results.sort(key=lambda x: x[1], reverse=True)
        return [r[0] for r in results[:limit]]
    
    def cleanup_expired(self) -> int:
        """清理过期洞见"""
        now = datetime.now()
        expired_ids = [
            iid for iid, insight in self.insights.items()
            if insight.expires_at and insight.expires_at < now
        ]
        
        for iid in expired_ids:
            self._remove_insight(iid)
        
        return len(expired_ids)
    
    def _remove_insight(self, insight_id: str):
        """移除洞见"""
        if insight_id in self.insights:
            insight = self.insights[insight_id]
            # 更新主题索引
            for topic in insight.related_topics:
                if topic in self.topic_index:
                    self.topic_index[topic] = [
                        iid for iid in self.topic_index[topic]
                        if iid != insight_id
                    ]
            del self.insights[insight_id]
    
    def update_usefulness(self, insight_id: str, delta: float = 0.1):
        """更新洞见实用性评分"""
        if insight_id in self.insights:
            insight = self.insights[insight_id]
            insight.usefulness_score = min(1.0, max(0.0, insight.usefulness_score + delta))
            
            # 根据评分调整优先级
            if insight.usefulness_score >= 0.8 and insight.priority == InsightPriority.LOW:
                insight.priority = InsightPriority.MEDIUM
    
    def get_summary(self) -> Dict:
        """获取洞见摘要"""
        type_counts = {}
        for insight in self.insights.values():
            t = insight.insight_type if isinstance(insight.insight_type, str) else insight.insight_type.value
            type_counts[t] = type_counts.get(t, 0) + 1
        
        priority_counts = {}
        for insight in self.insights.values():
            p = insight.priority if isinstance(insight.priority, str) else insight.priority.value
            priority_counts[p] = priority_counts.get(p, 0) + 1
        
        return {
            "total_insights": len(self.insights),
            "by_type": type_counts,
            "by_priority": priority_counts,
            "total_topics": len(self.topic_index),
            "avg_usefulness": sum(i.usefulness_score for i in self.insights.values()) / max(len(self.insights), 1)
        }
    
    def to_dict(self) -> Dict:
        """导出为字典"""
        return {
            "user_id": self.user_id,
            "insights": {iid: i.to_dict() for iid, i in self.insights.items()},
            "topic_index": self.topic_index
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'ConversationCube':
        """从字典导入"""
        cube = cls(user_id=data["user_id"])
        
        for iid, idata in data.get("insights", {}).items():
            insight = ConversationInsight(**idata)
            cube.insights[iid] = insight
        
        cube.topic_index = data.get("topic_index", {})
        return cube
