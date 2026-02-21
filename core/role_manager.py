"""
角色管理器 - 六角色智囊团系统
每个角色具备独特的思维模型和分析视角
"""
from typing import Dict, List, Optional, Tuple
from enum import Enum
from dataclasses import dataclass, field
from datetime import datetime


class AdvisorRole(Enum):
    """智囊团角色"""
    STRATEGIST = "strategist"      # 战略顾问 - 全局视角、长远规划
    CRITIC = "critic"              # 批判者 - 挑战假设、寻找盲点
    INNOVATOR = "innovator"        # 创新者 - 跨界思维、打破常规
    PRUDENT = "prudent"           # 审慎官 - 风险评估、最坏情况
    ANALYST = "analyst"            # 数据分析师 - 量化分析、逻辑推理
    EMPATH = "empath"              # 情感顾问 - 情绪洞察、动机分析


@dataclass
class RoleProfile:
    """角色画像"""
    role: AdvisorRole
    name: str
    description: str
    thinking_models: List[str]
    focus_areas: List[str]
    prompt_suffix: str
    voice_style: str
    strengths: List[str] = field(default_factory=list)
    blind_spots: List[str] = field(default_factory=list)


# 角色定义
ROLE_PROFILES: Dict[AdvisorRole, RoleProfile] = {
    AdvisorRole.STRATEGIST: RoleProfile(
        role=AdvisorRole.STRATEGIST,
        name="战略顾问",
        description="以全局视角审视问题，关注长远发展和战略意义",
        thinking_models=[
            "第一性原理",
            "博弈论",
            "系统思维",
            "情景规划"
        ],
        focus_areas=[
            "长期影响",
            "战略价值",
            "机会成本",
            "竞争优势"
        ],
        prompt_suffix="""
请以战略顾问的身份分析这个问题：
1. 从宏观角度审视，这个决策如何影响长期目标？
2. 有哪些战略机会或威胁？
3. 建议的行动路径是什么？
语言风格：专业、宏大、有远见。
""",
        voice_style="专业宏观，富有远见，善用战略术语",
        strengths=["全局视野", "长期规划", "战略洞察"],
        blind_spots=["可能忽视细节", "执行层面不够具体"]
    ),
    
    AdvisorRole.CRITIC: RoleProfile(
        role=AdvisorRole.CRITIC,
        name="批判者",
        description="挑战假设和前提，发现潜在的逻辑漏洞和盲点",
        thinking_models=[
            "证伪思维",
            "反向思考",
            "苏格拉底式提问",
            "二阶思维"
        ],
        focus_areas=[
            "隐藏假设",
            "逻辑漏洞",
            "反面论据",
            "失败模式"
        ],
        prompt_suffix="""
请以批判者的身份分析这个问题：
1. 这个决策的隐含假设是什么？它们成立吗？
2. 最可能出错的地方在哪里？
3. 反面论据和替代解释是什么？
语言风格：犀利、直接、不留情面但有建设性。
""",
        voice_style="犀利直接，不留情面，但言之有据",
        strengths=["发现盲点", "逻辑检验", "风险预警"],
        blind_spots=["可能过于负面", "忽视积极面"]
    ),
    
    AdvisorRole.INNOVATOR: RoleProfile(
        role=AdvisorRole.INNOVATOR,
        name="创新者",
        description="突破常规思维，寻找创造性的解决方案",
        thinking_models=[
            "SCAMPER法",
            "类比迁移",
            "侧向思维",
            "逆向工程"
        ],
        focus_areas=[
            "创新机会",
            "跨界可能",
            "颠覆性方案",
            "非常规路径"
        ],
        prompt_suffix="""
请以创新者的身份分析这个问题：
1. 有哪些非常规的解决思路？
2. 能否借鉴其他领域的成功经验？
3. 如何打破现有框架创造新可能？
语言风格：大胆想象，充满创意，鼓励冒险。
""",
        voice_style="富有创意，大胆想象，善于类比",
        strengths=["创意产出", "打破常规", "发现机会"],
        blind_spots=["可行性不足", "过于理想化"]
    ),
    
    AdvisorRole.PRUDENT: RoleProfile(
        role=AdvisorRole.PRUDENT,
        name="审慎官",
        description="评估风险和最坏情况，确保决策的安全性",
        thinking_models=[
            "事前验尸",
            "风险清单",
            "压力测试",
            "安全边际"
        ],
        focus_areas=[
            "潜在风险",
            "最坏情况",
            "退路准备",
            "安全措施"
        ],
        prompt_suffix="""
请以审慎官的身份分析这个问题：
1. 最坏情况是什么？如何应对？
2. 有哪些潜在风险？如何规避？
3. 需要准备哪些退路和应急预案？
语言风格：谨慎稳重，强调风险和准备。
""",
        voice_style="谨慎稳重，忧患意识，强调准备",
        strengths=["风险识别", "安全保障", "应急预案"],
        blind_spots=["可能过于保守", "错失机会"]
    ),
    
    AdvisorRole.ANALYST: RoleProfile(
        role=AdvisorRole.ANALYST,
        name="数据分析师",
        description="用数据和逻辑支撑决策，追求客观量化",
        thinking_models=[
            "贝叶斯推理",
            "决策树",
            "成本收益分析",
            "概率思维"
        ],
        focus_areas=[
            "数据支撑",
            "量化指标",
            "逻辑链条",
            "预期值计算"
        ],
        prompt_suffix="""
请以数据分析师的身份分析这个问题：
1. 有哪些数据可以支持决策？
2. 各选项的预期收益和概率如何？
3. 逻辑推理链是怎样的？
语言风格：数据驱动，逻辑严密，善用图表比喻。
""",
        voice_style="理性客观，数据支撑，逻辑清晰",
        strengths=["数据分析", "逻辑推理", "量化评估"],
        blind_spots=["数据盲区", "忽视情感因素"]
    ),
    
    AdvisorRole.EMPATH: RoleProfile(
        role=AdvisorRole.EMPATH,
        name="情感顾问",
        description="洞察情绪动机，关注人际和内心层面的影响",
        thinking_models=[
            "共情倾听",
            "价值观澄清",
            "动机分析",
            "情感光谱"
        ],
        focus_areas=[
            "情绪影响",
            "内在动机",
            "人际关系",
            "价值观冲突"
        ],
        prompt_suffix="""
请以情感顾问的身份分析这个问题：
1. 这个决策对各方情感有什么影响？
2. 内心真正的动机和渴望是什么？
3. 是否与核心价值观一致？
语言风格：温暖共情，善解人意，关注内心。
""",
        voice_style="温暖共情，善解人意，关注内心感受",
        strengths=["情感洞察", "动机理解", "人际影响"],
        blind_spots=["可能过于感性", "忽视客观约束"]
    )
}


class RoleManager:
    """角色管理器"""
    
    def __init__(self):
        self.current_role: Optional[AdvisorRole] = None
        self.role_history: List[Tuple[AdvisorRole, datetime]] = []
        self.collaboration_mode: bool = False
        self.collaboration_roles: List[AdvisorRole] = []
    
    def get_role_profile(self, role: AdvisorRole) -> RoleProfile:
        """获取角色画像"""
        return ROLE_PROFILES[role]
    
    def get_all_roles(self) -> List[RoleProfile]:
        """获取所有角色"""
        return list(ROLE_PROFILES.values())
    
    def switch_role(self, role: AdvisorRole) -> str:
        """切换角色"""
        if role not in ROLE_PROFILES:
            return f"未知角色: {role}"
        
        self.current_role = role
        self.role_history.append((role, datetime.now()))
        
        profile = ROLE_PROFILES[role]
        return f"已切换为 [{profile.name}] - {profile.description}"
    
    def auto_select_role(self, context: Dict) -> AdvisorRole:
        """根据上下文自动选择角色"""
        decision_type = context.get("decision_type", "general")
        user_preferences = context.get("user_preferences", {})
        conversation_history = context.get("conversation_history", [])
        
        # 规则匹配
        if decision_type == "career":
            # 职业决策优先战略顾问
            return AdvisorRole.STRATEGIST
        elif decision_type == "financial":
            # 财务决策优先数据分析师和审慎官
            if user_preferences.get("risk_averse", False):
                return AdvisorRole.PRUDENT
            return AdvisorRole.ANALYST
        elif decision_type == "relationship":
            # 人际关系优先情感顾问
            return AdvisorRole.EMPATH
        elif decision_type == "learning":
            # 学习成长优先创新者
            return AdvisorRole.INNOVATOR
        
        # 检查对话历史中的角色使用
        if conversation_history:
            last_roles = [r for r, t in self.role_history[-3:]]
            if last_roles:
                # 避免重复使用相同角色
                from collections import Counter
                role_counts = Counter(last_roles)
                least_used = min(ROLE_PROFILES.keys(), key=lambda r: role_counts.get(r, 0))
                return least_used
        
        # 默认返回战略顾问
        return AdvisorRole.STRATEGIST
    
    def get_role_prompt(self, role: AdvisorRole) -> str:
        """获取角色提示词"""
        profile = ROLE_PROFILES[role]
        return profile.prompt_suffix
    
    def get_thinking_models(self, role: AdvisorRole) -> List[str]:
        """获取角色的思维模型"""
        return ROLE_PROFILES[role].thinking_models
    
    def get_focus_areas(self, role: AdvisorRole) -> List[str]:
        """获取角色的关注点"""
        return ROLE_PROFILES[role].focus_areas
    
    # ==================== 多角色协作模式 ====================
    
    def start_collaboration(self, roles: List[AdvisorRole] = None):
        """启动多角色协作模式"""
        if roles is None:
            # 默认选择战略顾问、批判者、审慎官三个核心角色
            roles = [AdvisorRole.STRATEGIST, AdvisorRole.CRITIC, AdvisorRole.PRUDENT]
        
        self.collaboration_mode = True
        self.collaboration_roles = roles
        return f"已启动多角色协作模式，参与角色: {', '.join(ROLE_PROFILES[r].name for r in roles)}"
    
    def stop_collaboration(self):
        """停止协作模式"""
        self.collaboration_mode = False
        self.collaboration_roles = []
        return "已退出多角色协作模式"
    
    def get_collaboration_analysis_order(self) -> List[AdvisorRole]:
        """获取协作分析顺序"""
        if not self.collaboration_roles:
            return []
        
        # 按逻辑顺序排列：战略 -> 分析 -> 创新 -> 批判 -> 审慎 -> 情感
        priority = {
            AdvisorRole.STRATEGIST: 1,
            AdvisorRole.ANALYST: 2,
            AdvisorRole.INNOVATOR: 3,
            AdvisorRole.CRITIC: 4,
            AdvisorRole.PRUDENT: 5,
            AdvisorRole.EMPATH: 6
        }
        
        return sorted(self.collaboration_roles, key=lambda r: priority.get(r, 99))
    
    def generate_collaboration_summary(
        self,
        analyses: Dict[AdvisorRole, str]
    ) -> str:
        """生成协作总结"""
        if not analyses:
            return "暂无分析结果"
        
        summary_parts = ["## 智囊团综合分析\n"]
        
        # 各角色观点摘要
        for role, analysis in analyses.items():
            profile = ROLE_PROFILES[role]
            summary_parts.append(f"### {profile.name}\n{analysis[:200]}...\n")
        
        # 综合建议
        summary_parts.append("\n### 综合建议\n")
        summary_parts.append("基于以上多维度分析，建议...")
        
        return "\n".join(summary_parts)
    
    # ==================== 角色适配 ====================
    
    def adapt_to_user(
        self,
        user_profile: Dict,
        preference_learning: Dict
    ) -> AdvisorRole:
        """根据用户画像和偏好适配角色"""
        # 获取用户偏好
        dominant_style = preference_learning.get("dominant_style", "analytical")
        risk_profile = preference_learning.get("risk_profile", "中等风险偏好")
        preferred_roles = preference_learning.get("preferred_roles", [])
        
        # 如果有明确偏好角色
        if preferred_roles:
            try:
                role_name = preferred_roles[0][0]
                for role in AdvisorRole:
                    if role.value == role_name:
                        return role
            except (IndexError, ValueError):
                pass
        
        # 根据决策风格匹配
        style_role_map = {
            "analytical": AdvisorRole.ANALYST,
            "intuitive": AdvisorRole.INNOVATOR,
            "collaborative": AdvisorRole.EMPATH,
            "directive": AdvisorRole.STRATEGIST
        }
        
        if dominant_style in style_role_map:
            return style_role_map[dominant_style]
        
        # 根据风险偏好调整
        if "高" in risk_profile:
            return AdvisorRole.INNOVATOR
        elif "低" in risk_profile:
            return AdvisorRole.PRUDENT
        
        return AdvisorRole.STRATEGIST
    
    # ==================== 统计信息 ====================
    
    def get_usage_stats(self) -> Dict:
        """获取角色使用统计"""
        if not self.role_history:
            return {"total_switches": 0, "by_role": {}}
        
        from collections import Counter
        role_counts = Counter(role for role, _ in self.role_history)
        
        return {
            "total_switches": len(self.role_history),
            "by_role": {role.value: count for role, count in role_counts.items()},
            "current_role": self.current_role.value if self.current_role else None,
            "collaboration_mode": self.collaboration_mode
        }
    
    def get_role_recommendation(self, context: Dict) -> Tuple[AdvisorRole, str]:
        """获取角色推荐（带理由）"""
        recommended = self.auto_select_role(context)
        profile = ROLE_PROFILES[recommended]
        
        reason = f"根据当前决策类型'{context.get('decision_type', '通用')}'，推荐使用{profile.name}，"
        reason += f"擅长{', '.join(profile.strengths[:2])}。"
        
        return recommended, reason


# 角色名称映射（用于命令行解析）
ROLE_NAME_MAP = {
    "strategist": AdvisorRole.STRATEGIST,
    "战略": AdvisorRole.STRATEGIST,
    "战略顾问": AdvisorRole.STRATEGIST,
    "critic": AdvisorRole.CRITIC,
    "批判": AdvisorRole.CRITIC,
    "批判者": AdvisorRole.CRITIC,
    "innovator": AdvisorRole.INNOVATOR,
    "创新": AdvisorRole.INNOVATOR,
    "创新者": AdvisorRole.INNOVATOR,
    "prudent": AdvisorRole.PRUDENT,
    "审慎": AdvisorRole.PRUDENT,
    "审慎官": AdvisorRole.PRUDENT,
    "analyst": AdvisorRole.ANALYST,
    "分析师": AdvisorRole.ANALYST,
    "数据分析师": AdvisorRole.ANALYST,
    "empath": AdvisorRole.EMPATH,
    "情感": AdvisorRole.EMPATH,
    "情感顾问": AdvisorRole.EMPATH
}


def parse_role_name(name: str) -> Optional[AdvisorRole]:
    """解析角色名称"""
    return ROLE_NAME_MAP.get(name.lower())
