"""
智囊团AI助手主类 - 完整版
整合所有子系统：记忆、决策引擎、角色管理、对话流程
"""
from typing import Dict, List, Optional, Generator
from datetime import datetime
from pathlib import Path

from config.settings import settings
from config.prompt_templates import ROLE_PROMPTS, SYSTEM_PROMPT
from config.llm_config import get_available_models, get_model_config
from core.llm_client import LLMClient
from core.memory_system import WisdomMemorySystem
from core.decision_engine import DecisionEngine, DecisionType, DecisionContext, ThinkingModel
from core.role_manager import RoleManager, AdvisorRole, ROLE_PROFILES, parse_role_name
from core.conversation_flow import ConversationFlowEngine, ConversationContext, ConversationState
from utils.context_builder import ContextBuilder
from utils.memory_extractor import MemoryExtractor
from memory.preference_learning import PreferenceCategory, FeedbackType
from memory.conversation_cube import InsightType, InsightPriority
from memory.knowledge_graph import NodeType, RelationType
from utils.logger import logger


class WisdomAdvisor:
    """智囊团AI助手"""
    
    def __init__(self, user_id: str, model_key: str = None):
        self.user_id = user_id
        
        # 初始化LLM
        available = get_available_models()
        if not available:
            raise ValueError("未检测到可用的API密钥，请检查.env配置")
        
        self.model_key = model_key or available[0]
        LLMClient.initialize(enable_monitor=settings.ENABLE_TOKEN_MONITOR)
        
        # 初始化子系统
        self.memory_system = WisdomMemorySystem(user_id)
        self.decision_engine = DecisionEngine()
        self.role_manager = RoleManager()
        self.conversation_flow = ConversationFlowEngine()
        self.context_builder = ContextBuilder()
        self.memory_extractor = MemoryExtractor(self.model_key)
        
        # 对话状态
        self.conversation_context = self.conversation_flow.create_context(user_id)
        self.conversation_history: List[Dict] = []
        self.current_decision_context: Optional[DecisionContext] = None
        
        # 加载用户数据
        self._load_user_data()
        
        logger.info(f"智囊团助手已初始化: 用户={user_id}, 模型={self.model_key}")
    
    def _load_user_data(self):
        """加载用户数据"""
        # 加载用户画像
        profile = self.memory_system.retrieve_user_profile()
        if profile:
            logger.info(f"已加载用户画像")
        
        # 加载偏好
        patterns = self.memory_system.preference_learning.analyze_decision_patterns()
        if patterns.get("dominant_style"):
            logger.info(f"用户决策风格: {patterns['dominant_style']}")
    
    # ==================== 核心对话方法 ====================
    
    def chat(self, user_input: str) -> str:
        """发送消息并获取回复"""
        # 处理对话流程
        flow_result = self.conversation_flow.process_input(
            self.conversation_context,
            user_input
        )
        
        # 提取决策上下文
        if not self.current_decision_context:
            self.current_decision_context = self.decision_engine.extract_context(
                user_input,
                self.conversation_history
            )
        
        # 构建上下文
        profile = self.memory_system.retrieve_user_profile()
        memories = self._retrieve_relevant_memories(user_input)
        
        context = self.context_builder.build(
            user_input=user_input,
            user_profile=profile or {},
            memories=memories,
            decision_context=self.current_decision_context,
            conversation_history=self.conversation_history,
            current_role=self.role_manager.current_role.value if self.role_manager.current_role else None
        )
        
        # 获取系统提示词
        system_prompt = self._build_system_prompt()
        
        # 构建消息
        messages = self.context_builder.build_messages(context, system_prompt)
        
        # 调用LLM
        try:
            response = LLMClient.chat(
                messages=messages,
                model_key=self.model_key,
                task_type=self._get_task_type()
            )
        except Exception as e:
            logger.error(f"LLM调用失败: {e}")
            response = f"抱歉，我遇到了一些问题：{str(e)}"
        
        # 更新对话历史
        self.conversation_history.append({"role": "user", "content": user_input})
        self.conversation_history.append({"role": "assistant", "content": response})
        
        # 提取记忆
        self._extract_and_store_memories(user_input, response)
        
        # 保存对话
        self._save_conversation(user_input, response)
        
        return response
    
    def chat_stream(self, user_input: str) -> Generator[str, None, None]:
        """流式对话"""
        # 构建上下文
        profile = self.memory_system.retrieve_user_profile()
        memories = self._retrieve_relevant_memories(user_input)
        
        if not self.current_decision_context:
            self.current_decision_context = self.decision_engine.extract_context(
                user_input,
                self.conversation_history
            )
        
        context = self.context_builder.build(
            user_input=user_input,
            user_profile=profile or {},
            memories=memories,
            decision_context=self.current_decision_context,
            conversation_history=self.conversation_history,
            current_role=self.role_manager.current_role.value if self.role_manager.current_role else None
        )
        
        system_prompt = self._build_system_prompt()
        messages = self.context_builder.build_messages(context, system_prompt)
        
        full_response = ""
        
        try:
            for chunk in LLMClient.chat_stream(messages=messages, model_key=self.model_key):
                full_response += chunk
                yield chunk
        except Exception as e:
            logger.error(f"LLM流式调用失败: {e}")
            yield f"抱歉，我遇到了一些问题：{str(e)}"
        
        # 更新历史
        self.conversation_history.append({"role": "user", "content": user_input})
        self.conversation_history.append({"role": "assistant", "content": full_response})
        
        # 提取记忆
        self._extract_and_store_memories(user_input, full_response)
    
    # ==================== 角色管理 ====================
    
    def switch_role(self, role_name: str) -> str:
        """切换角色"""
        role = parse_role_name(role_name)
        if role:
            result = self.role_manager.switch_role(role)
            # 记录使用
            self.memory_system.preference_learning.record_role_usage(role.value)
            return result
        return f"未知角色: {role_name}。可用角色: strategist, critic, innovator, prudent, analyst, empath"
    
    def get_current_role(self) -> Optional[str]:
        """获取当前角色"""
        if self.role_manager.current_role:
            profile = ROLE_PROFILES[self.role_manager.current_role]
            return profile.name
        return None
    
    def get_all_roles(self) -> List[Dict]:
        """获取所有角色"""
        return [
            {
                "role": role.value,
                "name": profile.name,
                "description": profile.description,
                "thinking_models": profile.thinking_models
            }
            for role, profile in ROLE_PROFILES.items()
        ]
    
    # ==================== 决策分析 ====================
    
    def analyze_decision(self, question: str) -> Dict:
        """深度决策分析"""
        # 提取决策上下文
        context = self.decision_engine.extract_context(question, self.conversation_history)
        
        # 获取推荐思维模型
        user_prefs = self.memory_system.preference_learning.analyze_decision_patterns()
        frameworks = self.decision_engine.generate_analysis_framework(context, user_prefs)
        
        # 执行分析
        analyses = []
        from core.decision_engine import ThinkingModel
        for framework in frameworks[:2]:
            model = ThinkingModel(framework["model"])
            result = self.decision_engine.execute_analysis(model, context)
            analyses.append(result.to_dict())
        
        # 生成摘要
        summary = self.decision_engine.get_decision_summary(context, [
            self.decision_engine.execute_analysis(
                ThinkingModel(frameworks[0]["model"]) if frameworks else ThinkingModel.SWOT,
                context
            )
        ])
        
        return {
            "decision_type": context.decision_type.value,
            "complexity": context.complexity.value,
            "frameworks": frameworks,
            "analyses": analyses,
            "summary": summary
        }
    
    def multi_perspective_analysis(self, question: str) -> Dict:
        """多视角分析"""
        # 提取决策上下文
        context = self.decision_engine.extract_context(question, self.conversation_history)
        
        # 启动多角色协作
        self.role_manager.start_collaboration([
            AdvisorRole.STRATEGIST,
            AdvisorRole.CRITIC,
            AdvisorRole.PRUDENT
        ])
        
        analyses = {}
        
        # 获取分析顺序
        for role in self.role_manager.get_collaboration_analysis_order():
            profile = ROLE_PROFILES[role]
            
            # 构建角色特定提示
            role_prompt = profile.prompt_suffix
            
            # 调用LLM获取角色视角
            messages = [
                {"role": "system", "content": f"{SYSTEM_PROMPT}\n{role_prompt}"},
                {"role": "user", "content": question}
            ]
            
            try:
                response = LLMClient.chat(messages=messages, model_key=self.model_key)
                analyses[role.value] = response
            except Exception as e:
                analyses[role.value] = f"分析失败: {e}"
        
        # 生成综合总结
        summary = self.role_manager.generate_collaboration_summary(
            {AdvisorRole(r): a for r, a in analyses.items()}
        )
        
        # 停止协作模式
        self.role_manager.stop_collaboration()
        
        return {
            "question": question,
            "perspectives": analyses,
            "summary": summary
        }
    
    # ==================== 用户画像 ====================
    
    def get_user_profile(self) -> Optional[Dict]:
        """获取用户画像"""
        return self.memory_system.retrieve_user_profile()
    
    def update_user_profile(self, updates: Dict) -> Dict:
        """更新用户画像"""
        current = self.get_user_profile() or {}
        current.update(updates)
        self.memory_system.store_user_profile(current)
        return current
    
    # ==================== 记忆管理 ====================
    
    def get_decision_history(self, limit: int = 10) -> List[Dict]:
        """获取决策历史"""
        return self.memory_system.retrieve_decision_history(limit=limit)
    
    def get_insights(self, limit: int = 10) -> List[Dict]:
        """获取洞见列表"""
        return self.memory_system.retrieve_insights(limit=limit)
    
    def search_memories(self, query: str, limit: int = 5) -> List[Dict]:
        """搜索记忆"""
        return self.memory_system.search_relevant_memories(query, limit)
    
    def add_manual_insight(
        self,
        title: str,
        content: str,
        insight_type: str = "reflection"
    ):
        """手动添加洞见"""
        type_map = {
            "breakthrough": InsightType.BREAKTHROUGH,
            "pattern": InsightType.PATTERN,
            "method": InsightType.METHOD,
            "reflection": InsightType.REFLECTION,
            "lesson": InsightType.LESSON
        }
        self.memory_system.store_insight(
            title=title,
            content=content,
            insight_type=type_map.get(insight_type, InsightType.REFLECTION),
            priority=InsightPriority.HIGH
        )
    
    # ==================== 知识图谱 ====================
    
    def add_knowledge(
        self,
        concept: str,
        description: str = "",
        relations: List[Dict] = None
    ):
        """添加知识"""
        # 添加节点
        node = self.memory_system.add_knowledge_node(
            name=concept,
            node_type=NodeType.CONCEPT,
            description=description
        )
        
        # 添加关系
        if relations:
            for rel in relations:
                self.memory_system.add_knowledge_relation(
                    source_name=concept,
                    target_name=rel.get("target"),
                    relation_type=RelationType(rel.get("relation", "relates"))
                )
        
        return node
    
    def get_knowledge_graph(self, center: str = None, depth: int = 2) -> Dict:
        """获取知识图谱"""
        if center:
            return self.memory_system.get_knowledge_subgraph(center, depth)
        
        # 返回全局统计
        return self.memory_system.knowledge_graph.get_statistics()
    
    # ==================== 反馈与学习 ====================
    
    def provide_feedback(
        self,
        feedback_type: str,
        context: Dict = None,
        correction: str = None
    ):
        """提供反馈"""
        type_map = {
            "positive": FeedbackType.POSITIVE,
            "negative": FeedbackType.NEGATIVE,
            "neutral": FeedbackType.NEUTRAL,
            "correction": FeedbackType.CORRECTION
        }
        
        self.memory_system.preference_learning.process_feedback(
            type_map.get(feedback_type, FeedbackType.NEUTRAL),
            context or {},
            correction
        )
    
    def get_preference_summary(self) -> Dict:
        """获取偏好摘要"""
        return self.memory_system.preference_learning.analyze_decision_patterns()
    
    # ==================== 数据管理 ====================
    
    def export_memories(self) -> Dict:
        """导出所有记忆"""
        return self.memory_system.export_all()
    
    def import_memories(self, data: Dict):
        """导入记忆"""
        self.memory_system.import_all(data)
    
    def get_statistics(self) -> Dict:
        """获取统计信息"""
        stats = self.memory_system.get_statistics()
        stats["token_usage"] = LLMClient.get_token_statistics()
        stats["conversation_turns"] = len(self.conversation_history) // 2
        stats["current_role"] = self.role_manager.current_role.value if self.role_manager.current_role else None
        stats["role_usage"] = self.role_manager.get_usage_stats()
        return stats
    
    # ==================== 对话控制 ====================
    
    def clear_conversation(self):
        """清空对话历史"""
        self.conversation_history = []
        self.conversation_context = self.conversation_flow.create_context(self.user_id)
        self.current_decision_context = None
        logger.info(f"已清空对话历史: {self.user_id}")
    
    def reset_session(self):
        """重置会话"""
        self.clear_conversation()
        self.role_manager.current_role = None
        self.role_manager.stop_collaboration()
    
    def close(self):
        """关闭连接"""
        self.memory_system.close()
        logger.info(f"已关闭智囊团助手: {self.user_id}")
    
    # ==================== 内部方法 ====================
    
    def _build_system_prompt(self) -> str:
        """构建系统提示词"""
        base = SYSTEM_PROMPT
        
        # 添加角色提示
        if self.role_manager.current_role:
            profile = ROLE_PROFILES[self.role_manager.current_role]
            base += f"\n\n{profile.prompt_suffix}"
        
        return base
    
    def _retrieve_relevant_memories(self, query: str) -> List[Dict]:
        """检索相关记忆"""
        decision_type = self.current_decision_context.decision_type if self.current_decision_context else DecisionType.GENERAL
        
        return self.memory_system.search_relevant_memories(
            query,
            top_k=settings.MEMORY_RETRIEVAL_TOP_K
        )
    
    def _extract_and_store_memories(self, user_input: str, response: str):
        """提取并存储记忆"""
        if not settings.ENABLE_AUTO_INSIGHT_EXTRACTION:
            return
        
        try:
            results = self.memory_extractor.extract(user_input, response)
            
            for result in results:
                if result.extraction_type.value == "user_profile":
                    if settings.ENABLE_AUTO_PROFILE_UPDATE:
                        self.memory_system.store_user_profile(result.data)
                
                elif result.extraction_type.value == "insight":
                    self.memory_system.store_insight(
                        title=result.data.get("title", "洞见"),
                        content=result.data.get("content", ""),
                        insight_type=InsightType(result.data.get("insight_type", "reflection")),
                        priority=InsightPriority(result.data.get("priority", "medium"))
                    )
                
                elif result.extraction_type.value == "preference":
                    for pref in result.data.get("preferences", []):
                        # 容错处理：确保必要字段存在
                        if not all(k in pref for k in ["category", "value"]):
                            continue
                        try:
                            category = PreferenceCategory(pref["category"])
                            key = pref.get("key", "default")  # 默认 key
                            value = pref["value"]
                            self.memory_system.record_preference(category, key, value)
                        except (ValueError, KeyError) as e:
                            logger.debug(f"跳过无效偏好数据: {pref}, 错误: {e}")
                
                elif result.extraction_type.value == "knowledge":
                    for node in result.data.get("nodes", []):
                        self.memory_system.add_knowledge_node(
                            name=node["name"],
                            node_type=NodeType(node["node_type"]),
                            description=node.get("description", "")
                        )
        
        except Exception as e:
            logger.warning(f"记忆提取失败: {e}")
    
    def _save_conversation(self, user_input: str, response: str):
        """保存对话"""
        # 生成会话ID（基于日期）
        conversation_id = datetime.now().strftime("%Y%m%d")
        
        # 存储到 MemOS（如果启用）
        if hasattr(self.memory_system, 'store_conversation_to_memos'):
            messages = [
                {"role": "user", "content": user_input},
                {"role": "assistant", "content": response}
            ]
            self.memory_system.store_conversation_to_memos(messages, conversation_id)
        
        # 检测是否为决策讨论
        if self.current_decision_context and self.current_decision_context.options_identified:
            self.memory_system.store_decision_record({
                "title": user_input[:50],
                "description": user_input,
                "type": self.current_decision_context.decision_type.value,
                "options": self.current_decision_context.options_identified,
                "timestamp": datetime.now().isoformat()
            })
    
    def _get_task_type(self) -> str:
        """获取任务类型"""
        if not self.current_decision_context:
            return "general"
        
        complexity = self.current_decision_context.complexity.value
        if complexity in ["complex", "critical"]:
            return "complex"
        return "general"
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
