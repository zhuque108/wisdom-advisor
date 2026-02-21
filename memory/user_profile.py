"""
用户画像管理
"""
from typing import Dict, List, Optional
from datetime import datetime
from pydantic import BaseModel, Field


class UserProfile(BaseModel):
    """用户画像模型"""
    user_id: str
    name: Optional[str] = None
    age: Optional[int] = None
    occupation: Optional[str] = None
    
    # 性格特质
    personality_traits: Dict[str, float] = Field(default_factory=dict)
    # 例如: {"openness": 0.8, "conscientiousness": 0.7, "extraversion": 0.6}
    
    # 价值观
    values: List[str] = Field(default_factory=list)
    # 例如: ["家庭", "成长", "自由", "成就"]
    
    # 决策偏好
    decision_style: Optional[str] = None
    # 例如: "analytical", "intuitive", "collaborative"
    
    risk_tolerance: float = 0.5  # 0-1, 风险承受度
    
    # 兴趣爱好
    interests: List[str] = Field(default_factory=list)
    
    # 技能领域
    skills: Dict[str, int] = Field(default_factory=dict)
    # 例如: {"编程": 8, "沟通": 7, "领导力": 6}
    
    # 目标
    short_term_goals: List[str] = Field(default_factory=list)
    long_term_goals: List[str] = Field(default_factory=list)
    
    # 元数据
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
    
    def update(self, **kwargs):
        """更新画像"""
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
        self.updated_at = datetime.now()
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return self.model_dump(mode='json')


class UserProfileManager:
    """用户画像管理器"""
    
    def __init__(self, user_id: str):
        self.user_id = user_id
        self.profile: Optional[UserProfile] = None
    
    def create_profile(self, **kwargs) -> UserProfile:
        """创建用户画像"""
        self.profile = UserProfile(user_id=self.user_id, **kwargs)
        return self.profile
    
    def load_profile(self, profile_data: Dict) -> UserProfile:
        """加载用户画像"""
        self.profile = UserProfile(**profile_data)
        return self.profile
    
    def update_profile(self, updates: Dict) -> UserProfile:
        """更新用户画像"""
        if not self.profile:
            self.profile = UserProfile(user_id=self.user_id)
        
        for key, value in updates.items():
            if hasattr(self.profile, key):
                setattr(self.profile, key, value)
        
        self.profile.updated_at = datetime.now()
        return self.profile
    
    def add_skill(self, skill: str, level: int):
        """添加技能"""
        if not self.profile:
            self.profile = UserProfile(user_id=self.user_id)
        
        self.profile.skills[skill] = level
        self.profile.updated_at = datetime.now()
    
    def add_goal(self, goal: str, is_long_term: bool = False):
        """添加目标"""
        if not self.profile:
            self.profile = UserProfile(user_id=self.user_id)
        
        if is_long_term:
            self.profile.long_term_goals.append(goal)
        else:
            self.profile.short_term_goals.append(goal)
        
        self.profile.updated_at = datetime.now()
    
    def get_personality_summary(self) -> str:
        """获取性格摘要"""
        if not self.profile or not self.profile.personality_traits:
            return "性格特质尚未记录"
        
        traits = self.profile.personality_traits
        dominant_traits = [
            f"{trait}: {score:.1f}" 
            for trait, score in sorted(traits.items(), key=lambda x: x[1], reverse=True)[:3]
        ]
        return ", ".join(dominant_traits)
    
    def get_decision_style_description(self) -> str:
        """获取决策风格描述"""
        if not self.profile or not self.profile.decision_style:
            return "决策风格尚未明确"
        
        descriptions = {
            "analytical": "倾向于逻辑分析,重视数据和事实",
            "intuitive": "倾向于直觉判断,重视感受和灵感",
            "collaborative": "倾向于多方讨论,重视他人意见",
            "directive": "倾向于快速决策,重视效率和结果"
        }
        
        return descriptions.get(self.profile.decision_style, "决策风格未知")
