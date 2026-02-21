"""
成长轨迹追踪
"""
from typing import Dict, List, Optional
from datetime import datetime
from pydantic import BaseModel, Field
from enum import Enum


class GrowthCategory(Enum):
    """成长类别"""
    SKILL = "skill"              # 技能提升
    KNOWLEDGE = "knowledge"      # 知识增长
    MINDSET = "mindset"          # 认知突破
    BEHAVIOR = "behavior"        # 行为改变
    RELATIONSHIP = "relationship"  # 关系改善
    CAREER = "career"            # 职业发展


class GrowthMilestone(BaseModel):
    """成长里程碑模型"""
    milestone_id: str
    user_id: str
    
    # 基本信息
    title: str
    description: str
    category: GrowthCategory
    
    # 成长细节
    before_state: str
    after_state: str
    improvement: str
    
    # 关键因素
    key_factors: List[str] = Field(default_factory=list)
    challenges: List[str] = Field(default_factory=list)
    
    # 关联决策
    related_decision_ids: List[str] = Field(default_factory=list)
    
    # 时间
    achieved_at: datetime = Field(default_factory=datetime.now)
    
    # 元数据
    importance: int = 5  # 1-10, 重要性
    tags: List[str] = Field(default_factory=list)
    
    class Config:
        use_enum_values = True
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return self.model_dump(mode='json')


class GrowthTracker:
    """成长追踪器"""
    
    def __init__(self, user_id: str):
        self.user_id = user_id
        self.milestones: List[GrowthMilestone] = []
    
    def record_milestone(
        self,
        title: str,
        description: str,
        category: GrowthCategory,
        before_state: str,
        after_state: str,
        improvement: str
    ) -> GrowthMilestone:
        """记录成长里程碑"""
        milestone = GrowthMilestone(
            milestone_id=f"growth_{datetime.now().strftime('%Y%m%d%H%M%S')}",
            user_id=self.user_id,
            title=title,
            description=description,
            category=category,
            before_state=before_state,
            after_state=after_state,
            improvement=improvement
        )
        self.milestones.append(milestone)
        return milestone
    
    def get_milestones_by_category(self, category: GrowthCategory) -> List[GrowthMilestone]:
        """按类别获取里程碑"""
        return [m for m in self.milestones if m.category == category]
    
    def get_recent_milestones(self, limit: int = 10) -> List[GrowthMilestone]:
        """获取最近里程碑"""
        return sorted(
            self.milestones,
            key=lambda x: x.achieved_at,
            reverse=True
        )[:limit]
    
    def get_important_milestones(self, min_importance: int = 7) -> List[GrowthMilestone]:
        """获取重要里程碑"""
        return [m for m in self.milestones if m.importance >= min_importance]
    
    def analyze_growth_trajectory(self) -> Dict:
        """分析成长轨迹"""
        if not self.milestones:
            return {"total": 0, "categories": {}}
        
        # 按类别统计
        category_counts = {}
        for milestone in self.milestones:
            cat = milestone.category if isinstance(milestone.category, str) else milestone.category.value
            category_counts[cat] = category_counts.get(cat, 0) + 1
        
        # 时间分布
        recent_months = sum(
            1 for m in self.milestones
            if (datetime.now() - m.achieved_at).days < 30
        )
        
        # 平均重要性
        avg_importance = sum(m.importance for m in self.milestones) / len(self.milestones)
        
        return {
            "total": len(self.milestones),
            "by_category": category_counts,
            "recent_month": recent_months,
            "avg_importance": round(avg_importance, 2)
        }
    
    def identify_growth_patterns(self) -> List[str]:
        """识别成长模式"""
        patterns = []
        
        analysis = self.analyze_growth_trajectory()
        
        # 分析成长方向
        if analysis["by_category"]:
            dominant = max(analysis["by_category"].items(), key=lambda x: x[1])
            patterns.append(f"主要成长方向: {dominant[0]} ({dominant[1]}次)")
        
        # 分析成长速度
        if analysis["recent_month"] > 3:
            patterns.append("近期成长迅速,保持当前势头")
        elif analysis["recent_month"] > 0:
            patterns.append("保持稳定成长")
        else:
            patterns.append("近期成长记录较少,建议主动寻求挑战")
        
        return patterns
    
    def generate_growth_report(self) -> str:
        """生成成长报告"""
        analysis = self.analyze_growth_trajectory()
        patterns = self.identify_growth_patterns()
        
        report = f"# 成长轨迹报告\n\n"
        report += f"## 总览\n"
        report += f"- 总里程碑数: {analysis['total']}\n"
        report += f"- 近一月成长: {analysis['recent_month']}次\n"
        report += f"- 平均重要性: {analysis['avg_importance']}/10\n\n"
        
        report += f"## 分类统计\n"
        for cat, count in analysis["by_category"].items():
            report += f"- {cat}: {count}次\n"
        
        report += f"\n## 成长模式\n"
        for pattern in patterns:
            report += f"- {pattern}\n"
        
        # 最近里程碑
        report += f"\n## 最近里程碑\n"
        recent = self.get_recent_milestones(limit=5)
        for i, m in enumerate(recent, 1):
            report += f"{i}. {m.title} ({m.achieved_at.strftime('%Y-%m-%d')})\n"
        
        return report
