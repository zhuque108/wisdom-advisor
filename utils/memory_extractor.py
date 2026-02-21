"""
记忆提取器 - 增强版
从对话中自动提取结构化记忆，支持LLM辅助语义理解
"""
import json
import re
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from dataclasses import dataclass, field
from enum import Enum

from config.prompt_templates import MEMORY_EXTRACTION_PROMPT
from utils.logger import logger

from memory.conversation_cube import InsightType, InsightPriority
from memory.knowledge_graph import NodeType, RelationType
from memory.preference_learning import PreferenceCategory


class ExtractionType(Enum):
    """提取类型"""
    USER_PROFILE = "user_profile"
    DECISION_INFO = "decision_info"
    INSIGHT = "insight"
    KNOWLEDGE = "knowledge"
    PREFERENCE = "preference"
    GROWTH = "growth"


@dataclass
class ExtractionResult:
    """提取结果"""
    extraction_type: ExtractionType
    confidence: float
    data: Dict
    source: str = ""
    
    def to_dict(self) -> Dict:
        return {
            "type": self.extraction_type.value,
            "confidence": self.confidence,
            "data": self.data,
            "source": self.source
        }


class MemoryExtractor:
    """记忆提取器"""
    
    def __init__(self, model_key: str = "gpt-3.5"):
        self.model_key = model_key
        
        # 提取规则
        self.extraction_rules = {
            ExtractionType.USER_PROFILE: self._extract_user_profile_rules,
            ExtractionType.DECISION_INFO: self._extract_decision_info_rules,
            ExtractionType.INSIGHT: self._extract_insight_rules,
            ExtractionType.KNOWLEDGE: self._extract_knowledge_rules,
            ExtractionType.PREFERENCE: self._extract_preference_rules,
            ExtractionType.GROWTH: self._extract_growth_rules
        }
    
    def extract(
        self,
        user_input: str,
        response: str,
        use_llm: bool = True
    ) -> List[ExtractionResult]:
        """从对话中提取记忆"""
        results = []
        conversation = f"用户: {user_input}\n助手: {response}"
        
        # 规则提取
        for ext_type, rule_func in self.extraction_rules.items():
            try:
                result = rule_func(user_input, response)
                if result:
                    results.append(result)
            except Exception as e:
                logger.warning(f"规则提取失败 [{ext_type}]: {e}")
        
        # LLM增强提取
        if use_llm and len(results) < 3:
            llm_results = self._extract_with_llm(conversation)
            results.extend(llm_results)
        
        return results
    
    def _extract_user_profile_rules(
        self,
        user_input: str,
        response: str
    ) -> Optional[ExtractionResult]:
        """规则提取用户画像"""
        profile = {}
        
        # 年龄
        age_match = re.search(r'(\d{1,2})岁', user_input)
        if age_match:
            profile['age'] = int(age_match.group(1))
        
        # 职业
        job_patterns = [
            r'我是(.{2,10}?)(?:，|,|\s|。)',
            r'工作(是|为)(.{2,10}?)(?:，|,|\s|。)',
            r'职业(是|为)(.{2,10}?)(?:，|,|\s|。)',
            r'在(.{2,10}?)工作',
            r'(.{2,10}?)工程师',
            r'(.{2,10}?)经理'
        ]
        for pattern in job_patterns:
            match = re.search(pattern, user_input)
            if match:
                groups = match.groups()
                profile['occupation'] = groups[-1].strip() if groups else ""
                break
        
        # 价值观
        value_keywords = ['最看重', '重视', '在乎', '认为重要', '价值观']
        for keyword in value_keywords:
            if keyword in user_input:
                match = re.search(f'{keyword}(.{{2,15}}?)(?:，|,|。|$)', user_input)
                if match:
                    value = match.group(1).strip()
                    if 'values' not in profile:
                        profile['values'] = []
                    if value not in profile['values']:
                        profile['values'].append(value)
        
        # 决策风格
        if any(kw in user_input for kw in ['分析', '数据', '逻辑', '理性']):
            profile['decision_style'] = 'analytical'
        elif any(kw in user_input for kw in ['直觉', '感觉', '灵感']):
            profile['decision_style'] = 'intuitive'
        elif any(kw in user_input for kw in ['商量', '讨论', '问一下']):
            profile['decision_style'] = 'collaborative'
        
        # 风险偏好
        if any(kw in user_input for kw in ['高风险', '激进', '敢于冒险']):
            profile['risk_tolerance'] = 0.8
        elif any(kw in user_input for kw in ['稳妥', '保守', '安全']):
            profile['risk_tolerance'] = 0.3
        
        if profile:
            return ExtractionResult(
                extraction_type=ExtractionType.USER_PROFILE,
                confidence=0.7,
                data=profile,
                source=user_input[:100]
            )
        return None
    
    def _extract_decision_info_rules(
        self,
        user_input: str,
        response: str
    ) -> Optional[ExtractionResult]:
        """规则提取决策信息"""
        decision = {}
        
        # 检测决策类型
        type_keywords = {
            "career": ["工作", "职业", "跳槽", "升职", "offer"],
            "relationship": ["关系", "朋友", "家人", "伴侣", "感情"],
            "financial": ["投资", "理财", "消费", "买房", "股票"],
            "life": ["人生", "规划", "目标", "方向"],
            "learning": ["学习", "技能", "课程", "培训"]
        }
        
        for dtype, keywords in type_keywords.items():
            if any(kw in user_input for kw in keywords):
                decision['type'] = dtype
                break
        
        # 分割选项
        if "还是" in user_input:
            parts = re.split(r'还是|或者', user_input)
            options = [part.strip() for part in parts if len(part.strip()) > 2]
            if len(options) >= 2:
                decision['options'] = options[:4]
        
        # 检测决策标准
        criteria_keywords = ['看重', '关注', '重要', '优先考虑', '在乎']
        for keyword in criteria_keywords:
            if keyword in user_input:
                match = re.search(f'{keyword}(.{{2,20}}?)(?:，|,|。|$)', user_input)
                if match:
                    decision['criteria'] = match.group(1).strip()
                    break
        
        # 检测约束
        constraint_keywords = ['必须', '不能', '限制', '预算', '只有']
        for keyword in constraint_keywords:
            if keyword in user_input:
                match = re.search(f'{keyword}(.{{2,20}}?)(?:，|,|。|$)', user_input)
                if match:
                    if 'constraints' not in decision:
                        decision['constraints'] = []
                    decision['constraints'].append(match.group(1).strip())
        
        if decision and (decision.get('options') or decision.get('type')):
            return ExtractionResult(
                extraction_type=ExtractionType.DECISION_INFO,
                confidence=0.8,
                data=decision,
                source=user_input[:100]
            )
        return None
    
    def _extract_insight_rules(
        self,
        user_input: str,
        response: str
    ) -> Optional[ExtractionResult]:
        """规则提取洞见"""
        insight = {}
        
        # 检测突破性洞见
        breakthrough_keywords = ['原来', '突然明白', '终于理解', '恍然大悟', '领悟到']
        for keyword in breakthrough_keywords:
            if keyword in response:
                match = re.search(f'{keyword}(.{{5,50}}?)(?:。|$)', response)
                if match:
                    insight['title'] = "突破性洞见"
                    insight['content'] = match.group(1).strip()
                    insight['insight_type'] = InsightType.BREAKTHROUGH.value
                    insight['priority'] = InsightPriority.HIGH.value
                    break
        
        # 检测模式识别
        if not insight:
            pattern_keywords = ['模式', '规律', '发现一个', '总是', '每次']
            for keyword in pattern_keywords:
                if keyword in response:
                    match = re.search(f'{keyword}(.{{5,50}}?)(?:。|$)', response)
                    if match:
                        insight['title'] = "模式识别"
                        insight['content'] = match.group(1).strip()
                        insight['insight_type'] = InsightType.PATTERN.value
                        break
        
        # 检测方法论
        if not insight:
            method_keywords = ['方法', '步骤', '建议你', '可以尝试', '策略']
            for keyword in method_keywords:
                if keyword in response:
                    match = re.search(f'{keyword}(.{{5,100}}?)(?:。|$)', response)
                    if match:
                        insight['title'] = "方法论"
                        insight['content'] = match.group(1).strip()
                        insight['insight_type'] = InsightType.METHOD.value
                        break
        
        if insight:
            return ExtractionResult(
                extraction_type=ExtractionType.INSIGHT,
                confidence=0.75,
                data=insight,
                source=response[:100]
            )
        return None
    
    def _extract_knowledge_rules(
        self,
        user_input: str,
        response: str
    ) -> Optional[ExtractionResult]:
        """规则提取知识"""
        knowledge = {"nodes": [], "relations": []}
        
        # 提取概念
        # 查找"XX是XX"模式
        concept_patterns = [
            r'(.{2,10}?)是指(.{2,30}?)(?:，|。|$)',
            r'(.{2,10}?)就是(.{2,30}?)(?:，|。|$)',
            r'(.{2,10}?)的定义是(.{2,30}?)(?:，|。|$)'
        ]
        
        for pattern in concept_patterns:
            matches = re.findall(pattern, response)
            for match in matches:
                if len(match) == 2:
                    knowledge["nodes"].append({
                        "name": match[0].strip(),
                        "node_type": NodeType.CONCEPT.value,
                        "description": match[1].strip()
                    })
        
        # 提取因果关系
        causal_patterns = [
            r'(.{2,15}?)导致(.{2,15}?)(?:，|。|$)',
            r'(.{2,15}?)造成(.{2,15}?)(?:，|。|$)',
            r'因为(.{2,15}?)所以(.{2,15}?)(?:，|。|$)'
        ]
        
        for pattern in causal_patterns:
            matches = re.findall(pattern, response)
            for match in matches:
                if len(match) == 2:
                    knowledge["relations"].append({
                        "source": match[0].strip(),
                        "target": match[1].strip(),
                        "relation_type": RelationType.CAUSES.value
                    })
        
        if knowledge["nodes"] or knowledge["relations"]:
            return ExtractionResult(
                extraction_type=ExtractionType.KNOWLEDGE,
                confidence=0.6,
                data=knowledge,
                source=response[:100]
            )
        return None
    
    def _extract_preference_rules(
        self,
        user_input: str,
        response: str
    ) -> Optional[ExtractionResult]:
        """规则提取偏好"""
        preferences = []
        
        # 风险偏好
        if any(kw in user_input for kw in ['不想冒险', '求稳', '保守']):
            preferences.append({
                "category": PreferenceCategory.RISK_TOLERANCE.value,
                "key": "level",
                "value": 0.2
            })
        elif any(kw in user_input for kw in ['愿意冒险', '高风险高回报', '激进']):
            preferences.append({
                "category": PreferenceCategory.RISK_TOLERANCE.value,
                "key": "level",
                "value": 0.8
            })
        
        # 时间偏好
        if any(kw in user_input for kw in ['长期', '长远', '将来']):
            preferences.append({
                "category": PreferenceCategory.TIME_HORIZON.value,
                "key": "orientation",
                "value": 0.8  # 长期导向
            })
        elif any(kw in user_input for kw in ['短期', '当下', '现在']):
            preferences.append({
                "category": PreferenceCategory.TIME_HORIZON.value,
                "key": "orientation",
                "value": 0.3  # 短期导向
            })
        
        # 信息深度偏好
        if any(kw in user_input for kw in ['详细', '深入', '具体分析']):
            preferences.append({
                "category": PreferenceCategory.INFORMATION_DEPTH.value,
                "key": "depth",
                "value": 0.9
            })
        elif any(kw in user_input for kw in ['简单', '概括', '一句话']):
            preferences.append({
                "category": PreferenceCategory.INFORMATION_DEPTH.value,
                "key": "depth",
                "value": 0.3
            })
        
        if preferences:
            return ExtractionResult(
                extraction_type=ExtractionType.PREFERENCE,
                confidence=0.7,
                data={"preferences": preferences},
                source=user_input[:100]
            )
        return None
    
    def _extract_growth_rules(
        self,
        user_input: str,
        response: str
    ) -> Optional[ExtractionResult]:
        """规则提取成长"""
        growth = {}
        
        # 检测成长关键词
        growth_keywords = {
            "skill": ['学会', '掌握', '习得'],
            "knowledge": ['了解了', '认识到', '明白'],
            "mindset": ['转变', '改变观念', '新的认识'],
            "behavior": ['开始', '养成', '坚持']
        }
        
        for category, keywords in growth_keywords.items():
            for keyword in keywords:
                if keyword in user_input or keyword in response:
                    match = re.search(f'{keyword}(.{{2,30}}?)(?:，|。|$)', 
                                     user_input if keyword in user_input else response)
                    if match:
                        growth['category'] = category
                        growth['achievement'] = match.group(1).strip()
                        growth['milestone'] = f"{keyword}{match.group(1).strip()}"
                        break
            if growth:
                break
        
        if growth:
            return ExtractionResult(
                extraction_type=ExtractionType.GROWTH,
                confidence=0.65,
                data=growth,
                source=user_input[:100] if keyword in user_input else response[:100]
            )
        return None
    
    def _extract_with_llm(self, conversation: str) -> List[ExtractionResult]:
        """使用LLM增强提取"""
        from core.llm_client import LLMClient  # 延迟导入避免循环依赖
        results = []
        
        try:
            prompt = MEMORY_EXTRACTION_PROMPT.format(conversation=conversation)
            
            messages = [
                {"role": "system", "content": "你是一个记忆提取专家，负责从对话中提取结构化信息。请以JSON格式返回结果。"},
                {"role": "user", "content": prompt}
            ]
            
            extraction_result = LLMClient.chat(
                model_key=self.model_key,
                messages=messages,
                temperature=0.3
            )
            
            # 解析结果
            parsed = self._parse_extraction_result(extraction_result)
            
            if parsed.get("insights"):
                for insight in parsed["insights"]:
                    results.append(ExtractionResult(
                        extraction_type=ExtractionType.INSIGHT,
                        confidence=0.6,
                        data=insight
                    ))
            
            if parsed.get("preferences"):
                results.append(ExtractionResult(
                    extraction_type=ExtractionType.PREFERENCE,
                    confidence=0.6,
                    data={"preferences": parsed["preferences"]}
                ))
            
        except Exception as e:
            logger.warning(f"LLM记忆提取失败: {e}")
        
        return results
    
    def _parse_extraction_result(self, result: str) -> Dict:
        """解析LLM提取结果"""
        try:
            # 尝试提取JSON
            json_match = re.search(r'\{.*\}', result, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
        except json.JSONDecodeError:
            pass
        
        return {}
    
    def extract_and_summarize(
        self,
        conversations: List[Tuple[str, str]],
        max_insights: int = 5
    ) -> Dict:
        """批量提取并总结"""
        all_results = []
        
        for user_input, response in conversations:
            results = self.extract(user_input, response, use_llm=False)
            all_results.extend(results)
        
        # 按类型汇总
        summary = {
            "user_profile_updates": [],
            "decisions": [],
            "insights": [],
            "knowledge": [],
            "preferences": []
        }
        
        for result in all_results:
            if result.extraction_type == ExtractionType.USER_PROFILE:
                summary["user_profile_updates"].append(result.data)
            elif result.extraction_type == ExtractionType.DECISION_INFO:
                summary["decisions"].append(result.data)
            elif result.extraction_type == ExtractionType.INSIGHT:
                summary["insights"].append(result.data)
            elif result.extraction_type == ExtractionType.KNOWLEDGE:
                summary["knowledge"].append(result.data)
            elif result.extraction_type == ExtractionType.PREFERENCE:
                summary["preferences"].append(result.data)
        
        # 限制数量
        summary["insights"] = summary["insights"][:max_insights]
        
        return summary
