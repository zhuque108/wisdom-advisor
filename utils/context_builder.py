"""
上下文构建器 - 增强版
支持动态记忆检索、对话历史压缩和长上下文管理
"""
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from dataclasses import dataclass, field
import re
from collections import defaultdict

from core.decision_engine import DecisionType, DecisionContext


@dataclass
class ContextWindow:
    """上下文窗口"""
    max_tokens: int = 4096
    system_tokens: int = 500
    profile_tokens: int = 300
    memories_tokens: int = 800
    history_tokens: int = 2000
    query_tokens: int = 200
    
    def calculate_allocation(self, complexity: str = "moderate") -> Dict[str, int]:
        """根据复杂度动态分配"""
        base = {
            "system": self.system_tokens,
            "profile": self.profile_tokens,
            "memories": self.memories_tokens,
            "history": self.history_tokens,
            "query": self.query_tokens
        }
        
        if complexity == "high":
            base["memories"] = 1200
            base["history"] = 1500
        elif complexity == "low":
            base["memories"] = 400
            base["history"] = 2500
        
        return base


class MemoryRetriever:
    """记忆检索器"""
    
    def __init__(self):
        self.keyword_weights = {
            "exact_match": 3.0,
            "partial_match": 1.0,
            "semantic_match": 0.5
        }
    
    def retrieve(
        self,
        query: str,
        memories: List[Dict],
        decision_type: DecisionType,
        user_profile: Dict = None,
        top_k: int = 5
    ) -> List[Tuple[Dict, float]]:
        """检索相关记忆"""
        if not memories:
            return []
        
        # 构建查询向量（简化版）
        query_keywords = self._extract_keywords(query)
        
        # 计算每条记忆的相关性分数
        scored_memories = []
        for memory in memories:
            score = self._calculate_relevance(
                memory, query_keywords, decision_type, user_profile
            )
            if score > 0:
                scored_memories.append((memory, score))
        
        # 排序并返回top_k
        scored_memories.sort(key=lambda x: x[1], reverse=True)
        return scored_memories[:top_k]
    
    def _extract_keywords(self, text: str) -> List[str]:
        """提取关键词"""
        # 简单的分词和过滤
        words = re.findall(r'[\w\u4e00-\u9fff]+', text.lower())
        # 过滤停用词（简化版）
        stopwords = {'的', '是', '在', '了', '和', '与', '或', '但', '我', '你', '他', '她'}
        return [w for w in words if w not in stopwords and len(w) > 1]
    
    def _calculate_relevance(
        self,
        memory: Dict,
        query_keywords: List[str],
        decision_type: DecisionType,
        user_profile: Dict
    ) -> float:
        """计算相关性分数"""
        score = 0.0
        
        # 文本内容匹配
        content = str(memory).lower()
        for keyword in query_keywords:
            if keyword in content:
                score += self.keyword_weights["partial_match"]
            # 精确匹配加分
            if keyword in content.split():
                score += self.keyword_weights["exact_match"]
        
        # 决策类型匹配
        memory_type = memory.get("decision_type", memory.get("type", ""))
        if memory_type == decision_type.value:
            score += 2.0
        
        # 时间衰减
        timestamp = memory.get("timestamp", memory.get("created_at", ""))
        if timestamp:
            try:
                if isinstance(timestamp, str):
                    mem_time = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                else:
                    mem_time = timestamp
                days_old = (datetime.now() - mem_time.replace(tzinfo=None)).days
                decay = 1.0 / (1 + days_old / 30)  # 每月衰减
                score *= decay
            except:
                pass
        
        # 用户偏好加权
        if user_profile:
            # 检查是否与用户价值观相关
            values = user_profile.get("values", [])
            for value in values:
                if value in content:
                    score += 0.5
        
        return score
    
    def build_retrieval_query(
        self,
        user_input: str,
        decision_type: DecisionType,
        conversation_history: List[Dict] = None
    ) -> str:
        """构建检索查询"""
        query_parts = [user_input]
        
        # 添加决策类型关键词
        type_keywords = {
            DecisionType.CAREER: "职业 工作 发展",
            DecisionType.RELATIONSHIP: "关系 人际 沟通",
            DecisionType.FINANCIAL: "财务 投资 理财",
            DecisionType.LIFE: "人生 规划 目标",
            DecisionType.LEARNING: "学习 成长 技能",
            DecisionType.HEALTH: "健康 运动 生活方式",
        }
        
        if decision_type in type_keywords:
            query_parts.append(type_keywords[decision_type])
        
        # 从对话历史提取关键信息
        if conversation_history:
            recent = conversation_history[-3:]
            for msg in recent:
                if msg.get("role") == "user":
                    keywords = self._extract_keywords(msg.get("content", ""))
                    query_parts.extend(keywords[:3])
        
        return " ".join(query_parts)


class HistoryCompressor:
    """对话历史压缩器"""
    
    def __init__(self, max_turns: int = 10):
        self.max_turns = max_turns
    
    def compress(
        self,
        history: List[Dict],
        target_tokens: int = 2000
    ) -> List[Dict]:
        """压缩对话历史"""
        if not history:
            return []
        
        # 保留最近的完整对话
        recent = history[-self.max_turns * 2:] if len(history) > self.max_turns * 2 else history
        
        # 如果历史较短，直接返回
        if len(recent) <= 4:
            return recent
        
        # 压缩策略：保留最近几轮 + 摘要早期对话
        compressed = []
        
        # 保留最近4轮（8条消息）
        keep_recent = 8
        compressed.extend(recent[-keep_recent:])
        
        # 对早期对话生成摘要
        early_history = recent[:-keep_recent]
        if early_history:
            summary = self._create_summary(early_history)
            if summary:
                compressed.insert(0, {
                    "role": "system",
                    "content": f"[早期对话摘要] {summary}"
                })
        
        return compressed
    
    def _create_summary(self, messages: List[Dict]) -> str:
        """创建对话摘要"""
        topics = []
        decisions = []
        key_points = []
        
        for msg in messages:
            content = msg.get("content", "")
            
            # 提取主题
            if msg.get("role") == "user":
                # 简单提取主题
                sentences = content.split("。")
                if sentences:
                    topics.append(sentences[0][:50])
            
            # 提取决策相关
            if "决定" in content or "选择" in content:
                decisions.append(content[:30])
        
        # 构建摘要
        summary_parts = []
        if topics:
            unique_topics = list(dict.fromkeys(topics))[:3]
            summary_parts.append(f"讨论主题: {'; '.join(unique_topics)}")
        if decisions:
            summary_parts.append(f"相关决策: {decisions[0]}")
        
        return " | ".join(summary_parts)
    
    def estimate_tokens(self, messages: List[Dict]) -> int:
        """估算token数量"""
        total = 0
        for msg in messages:
            content = msg.get("content", "")
            # 简化估算：中文约1.5字符/token，英文约4字符/token
            chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', content))
            other_chars = len(content) - chinese_chars
            total += chinese_chars / 1.5 + other_chars / 4
        return int(total)


class ContextBuilder:
    """上下文构建器"""
    
    def __init__(self, max_context_tokens: int = 4096):
        self.window = ContextWindow(max_tokens=max_context_tokens)
        self.memory_retriever = MemoryRetriever()
        self.history_compressor = HistoryCompressor()
    
    def build(
        self,
        user_input: str,
        user_profile: Dict,
        memories: List[Dict],
        decision_context: DecisionContext,
        conversation_history: List[Dict],
        current_role: str = None
    ) -> Dict:
        """构建完整上下文"""
        # 动态分配token
        allocation = self.window.calculate_allocation(
            decision_context.complexity.value
        )
        
        # 1. 构建用户画像摘要
        profile_summary = self._summarize_profile(
            user_profile, 
            max_tokens=allocation["profile"]
        )
        
        # 2. 检索相关记忆
        relevant_memories = self.memory_retriever.retrieve(
            query=user_input,
            memories=memories,
            decision_type=decision_context.decision_type,
            user_profile=user_profile,
            top_k=5
        )
        memory_context = self._format_memories(
            relevant_memories,
            max_tokens=allocation["memories"]
        )
        
        # 3. 压缩对话历史
        compressed_history = self.history_compressor.compress(
            conversation_history,
            target_tokens=allocation["history"]
        )
        
        # 4. 构建决策上下文
        decision_info = self._build_decision_context(decision_context)
        
        # 5. 构建角色上下文
        role_context = self._build_role_context(current_role) if current_role else ""
        
        # 组装完整上下文
        context = {
            "user_input": user_input,
            "profile_summary": profile_summary,
            "memory_context": memory_context,
            "decision_context": decision_info,
            "conversation_history": compressed_history,
            "role_context": role_context,
            "metadata": {
                "decision_type": decision_context.decision_type.value,
                "complexity": decision_context.complexity.value,
                "memory_count": len(relevant_memories),
                "history_turns": len(compressed_history) // 2
            }
        }
        
        return context
    
    def _summarize_profile(self, profile: Dict, max_tokens: int = 300) -> str:
        """总结用户画像"""
        if not profile:
            return "新用户，画像尚未建立"
        
        parts = []
        
        # 基本信息
        if profile.get("occupation"):
            parts.append(f"职业: {profile['occupation']}")
        if profile.get("age"):
            parts.append(f"年龄段: {profile['age']}岁左右")
        
        # 核心特质
        if profile.get("values"):
            parts.append(f"价值观: {', '.join(profile['values'][:3])}")
        
        if profile.get("decision_style"):
            style_desc = {
                "analytical": "理性分析型",
                "intuitive": "直觉判断型",
                "collaborative": "协商讨论型",
                "directive": "果断决策型"
            }
            parts.append(f"决策风格: {style_desc.get(profile['decision_style'], profile['decision_style'])}")
        
        # 风险偏好
        risk = profile.get("risk_tolerance", 0.5)
        if risk > 0.7:
            parts.append("风险偏好: 较高")
        elif risk < 0.3:
            parts.append("风险偏好: 较低")
        
        # 目标
        if profile.get("short_term_goals"):
            parts.append(f"近期目标: {profile['short_term_goals'][0]}")
        
        return " | ".join(parts) if parts else "画像信息有限"
    
    def _format_memories(
        self,
        memories: List[Tuple[Dict, float]],
        max_tokens: int = 800
    ) -> List[Dict]:
        """格式化记忆"""
        formatted = []
        current_tokens = 0
        
        for memory, score in memories:
            # 提取关键信息
            if isinstance(memory, dict):
                entry = {}
                
                # 标题/决策
                if memory.get("title"):
                    entry["title"] = memory["title"]
                elif memory.get("decision"):
                    entry["title"] = f"过往决策: {memory['decision'][:30]}"
                
                # 内容/描述
                if memory.get("description"):
                    entry["content"] = memory["description"][:200]
                elif memory.get("analysis"):
                    entry["content"] = str(memory["analysis"])[:200]
                elif memory.get("insights"):
                    entry["content"] = "; ".join(memory["insights"][:3])
                
                # 相关性
                entry["relevance"] = round(score, 2)
                
                # 估算token
                entry_tokens = len(str(entry)) // 2
                if current_tokens + entry_tokens <= max_tokens:
                    formatted.append(entry)
                    current_tokens += entry_tokens
        
        return formatted
    
    def _build_decision_context(self, context: DecisionContext) -> Dict:
        """构建决策上下文"""
        return {
            "type": context.decision_type.value,
            "complexity": context.complexity.value,
            "options": context.options[:5],
            "criteria": context.criteria[:5],
            "constraints": context.constraints[:3],
            "stakeholders": context.stakeholders[:3],
            "risk_level": context.risk_level,
            "reversibility": context.reversibility
        }
    
    def _build_role_context(self, role_name: str) -> str:
        """构建角色上下文"""
        from core.role_manager import ROLE_PROFILES, AdvisorRole
        
        try:
            role = AdvisorRole(role_name)
            profile = ROLE_PROFILES.get(role)
            if profile:
                return f"当前角色: {profile.name} - {profile.description}"
        except:
            pass
        
        return ""
    
    def build_system_prompt(
        self,
        context: Dict,
        base_prompt: str
    ) -> str:
        """构建系统提示词"""
        parts = [base_prompt]
        
        # 用户画像
        if context.get("profile_summary"):
            parts.append(f"\n## 用户画像\n{context['profile_summary']}")
        
        # 相关记忆
        if context.get("memory_context"):
            parts.append("\n## 相关经验")
            for mem in context["memory_context"][:3]:
                parts.append(f"- {mem.get('title', '记忆')}: {mem.get('content', '')[:100]}")
        
        # 决策上下文
        if context.get("decision_context"):
            dc = context["decision_context"]
            parts.append(f"\n## 当前决策类型: {dc['type']}")
            if dc["options"]:
                parts.append(f"考虑选项: {', '.join(dc['options'][:3])}")
            if dc["criteria"]:
                parts.append(f"决策标准: {', '.join(dc['criteria'][:3])}")
        
        # 角色上下文
        if context.get("role_context"):
            parts.append(f"\n## {context['role_context']}")
        
        return "\n".join(parts)
    
    def build_messages(
        self,
        context: Dict,
        system_prompt: str
    ) -> List[Dict]:
        """构建消息列表"""
        messages = []
        
        # 系统消息
        full_system = self.build_system_prompt(context, system_prompt)
        messages.append({"role": "system", "content": full_system})
        
        # 对话历史
        if context.get("conversation_history"):
            messages.extend(context["conversation_history"])
        
        # 当前输入
        messages.append({"role": "user", "content": context["user_input"]})
        
        return messages
    
    def get_context_summary(self, context: Dict) -> str:
        """获取上下文摘要"""
        parts = []
        
        if context.get("profile_summary"):
            parts.append(f"用户: {context['profile_summary'][:50]}...")
        
        if context.get("memory_context"):
            parts.append(f"记忆: {len(context['memory_context'])}条相关")
        
        metadata = context.get("metadata", {})
        if metadata.get("decision_type"):
            parts.append(f"类型: {metadata['decision_type']}")
        if metadata.get("complexity"):
            parts.append(f"复杂度: {metadata['complexity']}")
        
        return " | ".join(parts)
