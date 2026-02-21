"""
决策引擎 - 增强版
支持多维度决策分析、思维模型选择和决策质量评估
"""
from typing import Dict, List, Optional, Tuple, Any
from enum import Enum
from dataclasses import dataclass, field
from datetime import datetime
import re


class DecisionType(Enum):
    """决策类型"""
    CAREER = "career"               # 职业决策
    RELATIONSHIP = "relationship"   # 人际关系
    FINANCIAL = "financial"         # 财务决策
    LIFE = "life"                   # 人生规划
    LEARNING = "learning"           # 学习成长
    HEALTH = "health"               # 健康决策
    GENERAL = "general"             # 通用决策


class ThinkingModel(Enum):
    """思维模型"""
    SWOT = "swot"                   # SWOT分析
    DECISION_TREE = "decision_tree" # 决策树
    COST_BENEFIT = "cost_benefit"   # 成本收益分析
    FIRST_PRINCIPLES = "first_principles"  # 第一性原理
    BAYESIAN = "bayesian"           # 贝叶斯推理
    PRE_MORTEM = "pre_mortem"       # 事前验尸
    SCENARIO = "scenario"           # 情景分析
    PRIORITY_MATRIX = "priority_matrix"  # 优先级矩阵
    SIX_THINKING = "six_thinking"   # 六顶思考帽
    INVERSION = "inversion"         # 逆向思维


class DecisionComplexity(Enum):
    """决策复杂度"""
    SIMPLE = "simple"       # 简单决策
    MODERATE = "moderate"   # 中等决策
    COMPLEX = "complex"     # 复杂决策
    CRITICAL = "critical"   # 关键决策


@dataclass
class DecisionContext:
    """决策上下文"""
    decision_type: DecisionType
    complexity: DecisionComplexity
    options: List[str] = field(default_factory=list)
    criteria: List[str] = field(default_factory=list)
    constraints: List[str] = field(default_factory=list)
    stakeholders: List[str] = field(default_factory=list)
    time_pressure: str = "normal"  # low, normal, high
    reversibility: str = "medium"  # low, medium, high
    risk_level: str = "medium"     # low, medium, high
    
    def to_dict(self) -> Dict:
        return {
            "decision_type": self.decision_type.value,
            "complexity": self.complexity.value,
            "options": self.options,
            "criteria": self.criteria,
            "constraints": self.constraints,
            "stakeholders": self.stakeholders,
            "time_pressure": self.time_pressure,
            "reversibility": self.reversibility,
            "risk_level": self.risk_level
        }


@dataclass
class AnalysisResult:
    """分析结果"""
    framework: str
    insights: List[str]
    recommendations: List[str]
    confidence: float = 0.5
    reasoning: str = ""
    
    def to_dict(self) -> Dict:
        return {
            "framework": self.framework,
            "insights": self.insights,
            "recommendations": self.recommendations,
            "confidence": self.confidence,
            "reasoning": self.reasoning
        }


class ThinkingModelSelector:
    """思维模型选择器"""
    
    # 决策类型到推荐思维模型的映射
    TYPE_MODEL_MAP: Dict[DecisionType, List[ThinkingModel]] = {
        DecisionType.CAREER: [
            ThinkingModel.SWOT,
            ThinkingModel.SCENARIO,
            ThinkingModel.FIRST_PRINCIPLES
        ],
        DecisionType.RELATIONSHIP: [
            ThinkingModel.SIX_THINKING,
            ThinkingModel.PRIORITY_MATRIX
        ],
        DecisionType.FINANCIAL: [
            ThinkingModel.COST_BENEFIT,
            ThinkingModel.BAYESIAN,
            ThinkingModel.SCENARIO
        ],
        DecisionType.LIFE: [
            ThinkingModel.FIRST_PRINCIPLES,
            ThinkingModel.INVERSION,
            ThinkingModel.SCENARIO
        ],
        DecisionType.LEARNING: [
            ThinkingModel.PRIORITY_MATRIX,
            ThinkingModel.DECISION_TREE
        ],
        DecisionType.HEALTH: [
            ThinkingModel.COST_BENEFIT,
            ThinkingModel.PRE_MORTEM
        ],
        DecisionType.GENERAL: [
            ThinkingModel.SWOT,
            ThinkingModel.COST_BENEFIT
        ]
    }
    
    # 复杂度到思维模型的映射
    COMPLEXITY_MODEL_MAP: Dict[DecisionComplexity, List[ThinkingModel]] = {
        DecisionComplexity.SIMPLE: [
            ThinkingModel.COST_BENEFIT,
            ThinkingModel.PRIORITY_MATRIX
        ],
        DecisionComplexity.MODERATE: [
            ThinkingModel.SWOT,
            ThinkingModel.DECISION_TREE,
            ThinkingModel.BAYESIAN
        ],
        DecisionComplexity.COMPLEX: [
            ThinkingModel.SCENARIO,
            ThinkingModel.FIRST_PRINCIPLES,
            ThinkingModel.SIX_THINKING
        ],
        DecisionComplexity.CRITICAL: [
            ThinkingModel.PRE_MORTEM,
            ThinkingModel.INVERSION,
            ThinkingModel.FIRST_PRINCIPLES
        ]
    }
    
    def select_models(
        self,
        context: DecisionContext,
        user_preferences: Dict = None
    ) -> List[ThinkingModel]:
        """选择适合的思维模型"""
        # 获取基于类型的推荐
        type_models = self.TYPE_MODEL_MAP.get(context.decision_type, [ThinkingModel.SWOT])
        
        # 获取基于复杂度的推荐
        complexity_models = self.COMPLEXITY_MODEL_MAP.get(context.complexity, [])
        
        # 合并推荐
        recommended = []
        seen = set()
        for model in type_models + complexity_models:
            if model not in seen:
                recommended.append(model)
                seen.add(model)
        
        # 根据用户偏好调整
        if user_preferences:
            preferred_style = user_preferences.get("thinking_style", "balanced")
            if preferred_style == "analytical":
                # 分析型优先
                analytical = [m for m in recommended if m in [
                    ThinkingModel.BAYESIAN, ThinkingModel.DECISION_TREE, 
                    ThinkingModel.COST_BENEFIT
                ]]
                if analytical:
                    recommended = analytical + [m for m in recommended if m not in analytical]
            elif preferred_style == "creative":
                # 创意型优先
                creative = [m for m in recommended if m in [
                    ThinkingModel.INVERSION, ThinkingModel.SIX_THINKING,
                    ThinkingModel.FIRST_PRINCIPLES
                ]]
                if creative:
                    recommended = creative + [m for m in recommended if m not in creative]
        
        return recommended[:3]  # 最多返回3个模型
    
    def get_model_description(self, model: ThinkingModel) -> Dict:
        """获取思维模型描述"""
        descriptions = {
            ThinkingModel.SWOT: {
                "name": "SWOT分析",
                "description": "分析优势、劣势、机会、威胁",
                "steps": ["识别内部优势Strengths", "识别内部劣势Weaknesses", 
                         "识别外部机会Opportunities", "识别外部威胁Threats",
                         "制定SO/WO/ST/WT策略"]
            },
            ThinkingModel.DECISION_TREE: {
                "name": "决策树分析",
                "description": "通过树状结构分解决策路径",
                "steps": ["确定决策节点", "列出可能选项", 
                         "评估每个选项的结果", "计算期望值", "选择最优路径"]
            },
            ThinkingModel.COST_BENEFIT: {
                "name": "成本收益分析",
                "description": "量化比较成本和收益",
                "steps": ["列出所有成本", "列出所有收益",
                         "量化成本和收益", "计算净收益", "比较各选项"]
            },
            ThinkingModel.FIRST_PRINCIPLES: {
                "name": "第一性原理",
                "description": "从基本真理出发重新思考",
                "steps": ["识别基本假设", "验证假设的真实性",
                         "从真实前提推导结论", "构建新的解决方案"]
            },
            ThinkingModel.BAYESIAN: {
                "name": "贝叶斯推理",
                "description": "基于概率更新信念",
                "steps": ["设定先验概率", "收集新证据",
                         "计算似然度", "更新后验概率", "基于概率决策"]
            },
            ThinkingModel.PRE_MORTEM: {
                "name": "事前验尸",
                "description": "假设失败倒推原因",
                "steps": ["假设决策已失败", "列出可能的失败原因",
                         "评估每个原因的可能性", "制定预防措施"]
            },
            ThinkingModel.SCENARIO: {
                "name": "情景分析",
                "description": "构建不同未来情景",
                "steps": ["识别关键不确定性", "构建情景矩阵",
                         "描述各种情景", "评估各情景下的表现", "制定应对策略"]
            },
            ThinkingModel.PRIORITY_MATRIX: {
                "name": "优先级矩阵",
                "description": "按重要性和紧急性分类",
                "steps": ["列出所有任务/选项", "评估重要性",
                         "评估紧急性", "放入四象限", "按优先级处理"]
            },
            ThinkingModel.SIX_THINKING: {
                "name": "六顶思考帽",
                "description": "多角度思考问题",
                "steps": ["白帽：客观事实", "红帽：情感直觉",
                         "黑帽：批判风险", "黄帽：积极利益",
                         "绿帽：创意方案", "蓝帽：整体控制"]
            },
            ThinkingModel.INVERSION: {
                "name": "逆向思维",
                "description": "反向思考避免失败",
                "steps": ["定义成功", "想象失败的样子",
                         "列出导致失败的因素", "制定避免失败的措施"]
            }
        }
        return descriptions.get(model, {"name": model.value, "description": "未知模型", "steps": []})


class DecisionFramework:
    """决策框架"""
    
    def swot_analysis(self, context: str, options: List[str]) -> AnalysisResult:
        """SWOT分析"""
        return AnalysisResult(
            framework="SWOT分析",
            insights=[
                "内部优势(Strengths)：识别核心竞争优势",
                "内部劣势(Weaknesses)：承认并改进的方面",
                "外部机会(Opportunities)：市场和环境趋势",
                "外部威胁(Threats)：潜在风险和挑战"
            ],
            recommendations=[
                "SO策略：利用优势抓住机会",
                "WO策略：克服劣势抓住机会",
                "ST策略：利用优势应对威胁",
                "WT策略：减少劣势规避威胁"
            ],
            confidence=0.7
        )
    
    def decision_tree_analysis(
        self,
        options: List[str],
        criteria: List[str]
    ) -> AnalysisResult:
        """决策树分析"""
        insights = ["决策节点：需要做出的关键选择"]
        for i, option in enumerate(options[:5], 1):
            insights.append(f"分支{i}：{option}")
        
        insights.append("每个分支需评估：可能性、结果价值、风险")
        
        return AnalysisResult(
            framework="决策树分析",
            insights=insights,
            recommendations=[
                "计算每个选项的期望值",
                "考虑不确定性对结果的影响",
                "选择期望值最高的选项"
            ],
            confidence=0.6
        )
    
    def cost_benefit_analysis(self, option: str) -> AnalysisResult:
        """成本收益分析"""
        return AnalysisResult(
            framework="成本收益分析",
            insights=[
                "直接成本：金钱、时间、精力投入",
                "间接成本：机会成本、潜在风险",
                "直接收益：明确的价值回报",
                "间接收益：长期影响、附加价值"
            ],
            recommendations=[
                "量化所有成本和收益",
                "考虑时间价值（折现）",
                "计算净收益 = 总收益 - 总成本",
                "选择净收益最大且风险可控的选项"
            ],
            confidence=0.65
        )
    
    def first_principles_analysis(self, problem: str) -> AnalysisResult:
        """第一性原理分析"""
        return AnalysisResult(
            framework="第一性原理",
            insights=[
                "解构：将问题分解为基本组成部分",
                "质疑：挑战现有假设和常规做法",
                "重建：基于基本真理构建新方案"
            ],
            recommendations=[
                "列出所有假设并逐一验证",
                "寻找不可再简化的基本事实",
                "从基本事实出发重新推理",
                "忽略\"别人都是这样做的\"这类理由"
            ],
            confidence=0.75
        )
    
    def pre_mortem_analysis(self, decision: str) -> AnalysisResult:
        """事前验尸分析"""
        return AnalysisResult(
            framework="事前验尸",
            insights=[
                "假设：决策执行一年后彻底失败",
                "原因：列出所有可能导致失败的原因",
                "预防：针对每个原因制定预防措施"
            ],
            recommendations=[
                "想象具体的失败场景",
                "不局限于\"可能的\"原因，考虑所有可能性",
                "为每个高风险原因制定应对方案",
                "建立检查点监控早期预警信号"
            ],
            confidence=0.7
        )
    
    def scenario_analysis(
        self,
        options: List[str],
        uncertainties: List[str] = None
    ) -> AnalysisResult:
        """情景分析"""
        uncertainties = uncertainties or ["经济环境", "竞争态势", "技术发展"]
        
        scenarios = []
        for i, u in enumerate(uncertainties[:4], 1):
            scenarios.append(f"情景{i}：{u}向好/向坏")
        
        return AnalysisResult(
            framework="情景分析",
            insights=[
                "关键不确定性：" + "、".join(uncertainties),
                *scenarios,
                "评估每个选项在各情景下的表现"
            ],
            recommendations=[
                "为最可能情景制定主要策略",
                "为极端情景准备应急方案",
                "保持灵活性以适应情景变化"
            ],
            confidence=0.65
        )


class DecisionEngine:
    """决策引擎"""
    
    def __init__(self):
        self.framework = DecisionFramework()
        self.model_selector = ThinkingModelSelector()
    
    def classify_decision(self, user_input: str) -> DecisionType:
        """分类决策类型"""
        keywords = {
            DecisionType.CAREER: ["工作", "职业", "跳槽", "升职", "转行", "求职", "offer", "辞职", "创业"],
            DecisionType.RELATIONSHIP: ["关系", "朋友", "家人", "伴侣", "沟通", "冲突", "感情", "婚姻", "恋爱"],
            DecisionType.FINANCIAL: ["投资", "理财", "消费", "储蓄", "买房", "贷款", "股票", "基金", "保险"],
            DecisionType.LIFE: ["人生", "规划", "目标", "梦想", "意义", "价值", "方向", "选择"],
            DecisionType.LEARNING: ["学习", "技能", "课程", "培训", "提升", "成长", "考研", "考证"],
            DecisionType.HEALTH: ["健康", "运动", "饮食", "睡眠", "医疗", "减肥", "养生"],
        }
        
        scores = {}
        for decision_type, words in keywords.items():
            score = sum(1 for word in words if word in user_input)
            if score > 0:
                scores[decision_type] = score
        
        if scores:
            return max(scores.items(), key=lambda x: x[1])[0]
        
        return DecisionType.GENERAL
    
    def assess_complexity(
        self,
        context: DecisionContext,
        user_input: str
    ) -> DecisionComplexity:
        """评估决策复杂度"""
        score = 0
        
        # 选项数量
        if len(context.options) > 5:
            score += 2
        elif len(context.options) > 2:
            score += 1
        
        # 利益相关者
        if len(context.stakeholders) > 3:
            score += 2
        elif len(context.stakeholders) > 1:
            score += 1
        
        # 时间压力
        if context.time_pressure == "high":
            score += 1
        
        # 不可逆性
        if context.reversibility == "low":
            score += 2
        
        # 风险等级
        if context.risk_level == "high":
            score += 2
        
        # 文本复杂度
        if len(user_input) > 200:
            score += 1
        if "?" in user_input and user_input.count("?") > 2:
            score += 1
        
        # 判断复杂度
        if score >= 7:
            return DecisionComplexity.CRITICAL
        elif score >= 5:
            return DecisionComplexity.COMPLEX
        elif score >= 2:
            return DecisionComplexity.MODERATE
        else:
            return DecisionComplexity.SIMPLE
    
    def extract_context(
        self,
        user_input: str,
        conversation_history: List[Dict] = None
    ) -> DecisionContext:
        """从对话中提取决策上下文"""
        decision_type = self.classify_decision(user_input)
        
        context = DecisionContext(
            decision_type=decision_type,
            complexity=DecisionComplexity.SIMPLE
        )
        
        # 提取选项
        if "还是" in user_input:
            parts = re.split(r'还是|或者', user_input)
            for part in parts:
                part = part.strip()
                if part and len(part) > 2:
                    context.options.append(part)
        
        # 提取标准
        criteria_keywords = ['看重', '关注', '重要', '优先考虑', '在乎', '希望']
        for keyword in criteria_keywords:
            if keyword in user_input:
                match = re.search(f'{keyword}(.{{2,20}}?)(?:，|,|。|$)', user_input)
                if match:
                    context.criteria.append(match.group(1).strip())
        
        # 提取约束
        constraint_keywords = ['必须', '不能', '限制', '只有', '只有', '预算']
        for keyword in constraint_keywords:
            if keyword in user_input:
                match = re.search(f'{keyword}(.{{2,20}}?)(?:，|,|。|$)', user_input)
                if match:
                    context.constraints.append(match.group(1).strip())
        
        # 评估复杂度
        context.complexity = self.assess_complexity(context, user_input)
        
        return context
    
    def generate_analysis_framework(
        self,
        context: DecisionContext,
        user_preferences: Dict = None
    ) -> List[Dict]:
        """生成分析框架"""
        # 选择思维模型
        models = self.model_selector.select_models(context, user_preferences)
        
        frameworks = []
        for model in models:
            model_info = self.model_selector.get_model_description(model)
            frameworks.append({
                "model": model.value,
                "name": model_info["name"],
                "description": model_info["description"],
                "steps": model_info["steps"]
            })
        
        return frameworks
    
    def execute_analysis(
        self,
        model: ThinkingModel,
        context: DecisionContext
    ) -> AnalysisResult:
        """执行具体分析"""
        if model == ThinkingModel.SWOT:
            return self.framework.swot_analysis(
                str(context.options),
                context.options
            )
        elif model == ThinkingModel.DECISION_TREE:
            return self.framework.decision_tree_analysis(
                context.options,
                context.criteria
            )
        elif model == ThinkingModel.COST_BENEFIT:
            option = context.options[0] if context.options else "当前选项"
            return self.framework.cost_benefit_analysis(option)
        elif model == ThinkingModel.FIRST_PRINCIPLES:
            return self.framework.first_principles_analysis(
                str(context.options)
            )
        elif model == ThinkingModel.PRE_MORTEM:
            return self.framework.pre_mortem_analysis(
                str(context.options)
            )
        elif model == ThinkingModel.SCENARIO:
            return self.framework.scenario_analysis(
                context.options,
                context.criteria
            )
        else:
            return self.framework.swot_analysis(
                str(context.options),
                context.options
            )
    
    def evaluate_decision_quality(self, decision: Dict) -> Dict:
        """评估决策质量"""
        scores = {
            "clarity": 0,        # 清晰度
            "rationality": 0,    # 理性程度
            "completeness": 0,   # 完整性
            "actionability": 0,  # 可执行性
            "confidence": 0      # 信心度
        }
        
        # 清晰度：选项明确程度
        if decision.get("options"):
            scores["clarity"] = min(len(decision["options"]) * 2.5, 10)
        
        # 理性程度：分析深度
        if decision.get("analysis"):
            scores["rationality"] = min(len(decision["analysis"]) * 2, 10)
        
        # 完整性：考虑因素全面性
        if decision.get("criteria"):
            scores["completeness"] = min(len(decision["criteria"]) * 2, 10)
        
        # 可执行性：下一步明确性
        if decision.get("next_steps"):
            scores["actionability"] = min(len(decision["next_steps"]) * 2, 10)
        
        # 信心度：决策者信心
        if decision.get("confidence"):
            scores["confidence"] = decision["confidence"] * 10
        
        overall = sum(scores.values()) / len(scores)
        
        return {
            "scores": scores,
            "overall": overall,
            "grade": self._get_grade(overall)
        }
    
    def _get_grade(self, score: float) -> str:
        """获取评级"""
        if score >= 8:
            return "优秀"
        elif score >= 6:
            return "良好"
        elif score >= 4:
            return "一般"
        else:
            return "需改进"
    
    def get_decision_summary(
        self,
        context: DecisionContext,
        analyses: List[AnalysisResult]
    ) -> Dict:
        """生成决策摘要"""
        all_insights = []
        all_recommendations = []
        
        for analysis in analyses:
            all_insights.extend(analysis.insights)
            all_recommendations.extend(analysis.recommendations)
        
        # 去重
        unique_insights = list(dict.fromkeys(all_insights))[:10]
        unique_recommendations = list(dict.fromkeys(all_recommendations))[:5]
        
        return {
            "decision_type": context.decision_type.value,
            "complexity": context.complexity.value,
            "options": context.options,
            "criteria": context.criteria,
            "constraints": context.constraints,
            "key_insights": unique_insights,
            "recommendations": unique_recommendations,
            "confidence": sum(a.confidence for a in analyses) / max(len(analyses), 1)
        }
