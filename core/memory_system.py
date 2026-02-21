"""
记忆系统 - 完整的MemOS多MemCube架构
整合四个记忆立方体：用户画像、决策档案、对话洞见、知识图谱
"""
import json
from typing import Dict, List, Optional, Any
from datetime import datetime
from pathlib import Path

from config.settings import settings
from utils.logger import logger

# 内存模块
from memory.user_profile import UserProfile, UserProfileManager
from memory.decision_history import DecisionRecord, DecisionHistoryManager, DecisionStatus
from memory.cognitive_patterns import CognitivePattern, CognitivePatternManager
from memory.growth_tracker import GrowthTracker, GrowthCategory
from memory.conversation_cube import ConversationCube, InsightType, InsightPriority
from memory.knowledge_graph import KnowledgeGraph, NodeType, RelationType
from memory.preference_learning import PreferenceLearning, PreferenceCategory

# MemOS支持
try:
    from utils.memos_client import MemOSClient
    MEMOS_AVAILABLE = True
except ImportError:
    MEMOS_AVAILABLE = False
    logger.warning("MemOS客户端未安装，将使用本地存储模式")


class MemoryCube:
    """记忆立方体基类"""
    
    def __init__(self, cube_id: str, user_id: str):
        self.cube_id = cube_id
        self.user_id = user_id
        self.data: Dict = {}
        self.updated_at: datetime = datetime.now()
    
    def to_dict(self) -> Dict:
        return {
            "cube_id": self.cube_id,
            "user_id": self.user_id,
            "data": self.data,
            "updated_at": self.updated_at.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'MemoryCube':
        cube = cls(data["cube_id"], data["user_id"])
        cube.data = data.get("data", {})
        cube.updated_at = datetime.fromisoformat(data["updated_at"]) if data.get("updated_at") else datetime.now()
        return cube


class WisdomMemorySystem:
    """智慧记忆系统 - 多MemCube架构"""
    
    def __init__(self, user_id: str):
        self.user_id = user_id
        self.db_path = settings.DATA_DIR / "memories.db"
        
        # 初始化四个MemCube
        self.user_profile_manager = UserProfileManager(user_id)
        self.decision_history_manager = DecisionHistoryManager(user_id)
        self.cognitive_pattern_manager = CognitivePatternManager(user_id)
        self.growth_tracker = GrowthTracker(user_id)
        
        # 新增MemCubes
        self.conversation_cube = ConversationCube(user_id)
        self.knowledge_graph = KnowledgeGraph(user_id)
        self.preference_learning = PreferenceLearning(user_id)
        
        # MemOS后端
        self.memos = None
        self.backend = "local"
        
        # 初始化存储
        self._init_storage()
    
    def _init_storage(self):
        """初始化存储后端"""
        # 尝试使用MemOS
        if MEMOS_AVAILABLE and settings.MEMOS_API_KEY:
            try:
                self.memos = MemOSClient(
                    api_key=settings.MEMOS_API_KEY,
                    base_url=settings.MEMOS_BASE_URL
                )
                # 测试连接
                if self.memos.test_connection():
                    self.backend = "memos"
                    logger.info(f"已连接MemOS后端: {settings.MEMOS_BASE_URL}")
                else:
                    logger.warning("MemOS连接测试失败，使用本地存储")
            except Exception as e:
                logger.warning(f"MemOS连接失败，使用本地存储: {e}")
        
        # 初始化SQLite
        self._init_sqlite()
    
    def _init_sqlite(self):
        """初始化SQLite存储"""
        import sqlite3
        self.conn = sqlite3.connect(str(self.db_path))
        self._create_tables()
        logger.info(f"已初始化本地存储: {self.db_path}")
    
    def _create_tables(self):
        """创建数据表"""
        cursor = self.conn.cursor()
        
        # 用户画像表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_profiles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL UNIQUE,
                profile_data TEXT NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # 决策历史表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS decision_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                decision_id TEXT NOT NULL UNIQUE,
                user_id TEXT NOT NULL,
                decision_type TEXT NOT NULL,
                decision_data TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # 对话洞见表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS conversation_insights (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                insight_id TEXT NOT NULL UNIQUE,
                user_id TEXT NOT NULL,
                insight_type TEXT NOT NULL,
                insight_data TEXT NOT NULL,
                priority TEXT DEFAULT 'medium',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # 知识图谱节点表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS knowledge_nodes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                node_id TEXT NOT NULL UNIQUE,
                user_id TEXT NOT NULL,
                node_type TEXT NOT NULL,
                node_data TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # 知识图谱边表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS knowledge_edges (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                edge_id TEXT NOT NULL UNIQUE,
                user_id TEXT NOT NULL,
                source_id TEXT NOT NULL,
                target_id TEXT NOT NULL,
                relation_type TEXT NOT NULL,
                edge_data TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # 偏好学习表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS preference_learning (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                category TEXT NOT NULL,
                pref_key TEXT NOT NULL,
                pref_data TEXT NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(user_id, category, pref_key)
            )
        """)
        
        # 认知模式表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS cognitive_patterns (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                pattern_type TEXT NOT NULL,
                pattern_data TEXT NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # 成长轨迹表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS growth_tracker (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                milestone_id TEXT NOT NULL UNIQUE,
                user_id TEXT NOT NULL,
                category TEXT NOT NULL,
                milestone_data TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        self.conn.commit()
    
    # ==================== MemCube 1: 用户画像 ====================
    
    def store_user_profile(self, profile_data: Dict):
        """存储用户画像"""
        # 更新内存管理器
        if self.user_profile_manager.profile:
            self.user_profile_manager.update_profile(profile_data)
        else:
            self.user_profile_manager.create_profile(**profile_data)
        
        # 持久化存储
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO user_profiles (user_id, profile_data, updated_at)
            VALUES (?, ?, ?)
        """, (self.user_id, json.dumps(profile_data, ensure_ascii=False), datetime.now()))
        self.conn.commit()
        
        # 同步到知识图谱
        self._sync_profile_to_graph(profile_data)
        
        logger.info(f"已更新用户画像: {self.user_id}")
    
    def retrieve_user_profile(self) -> Optional[Dict]:
        """检索用户画像"""
        # 先从内存获取
        if self.user_profile_manager.profile:
            return self.user_profile_manager.profile.to_dict()
        
        # 从数据库获取
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT profile_data FROM user_profiles WHERE user_id = ?",
            (self.user_id,)
        )
        row = cursor.fetchone()
        if row:
            profile_data = json.loads(row[0])
            self.user_profile_manager.load_profile(profile_data)
            return profile_data
        return None
    
    def _sync_profile_to_graph(self, profile_data: Dict):
        """同步用户画像到知识图谱"""
        # 添加价值观节点
        for value in profile_data.get("values", []):
            self.knowledge_graph.add_node(
                name=value,
                node_type=NodeType.VALUE,
                description=f"用户核心价值观: {value}"
            )
        
        # 添加目标节点
        for goal in profile_data.get("long_term_goals", []):
            self.knowledge_graph.add_node(
                name=goal,
                node_type=NodeType.GOAL,
                description=f"用户长期目标: {goal}"
            )
    
    # ==================== MemCube 2: 决策档案 ====================
    
    def store_decision_record(self, decision: Dict):
        """存储决策记录"""
        decision_id = decision.get("decision_id", f"dec_{datetime.now().strftime('%Y%m%d%H%M%S')}")
        
        # 更新内存管理器
        record = self.decision_history_manager.create_decision(
            title=decision.get("title", "未命名决策"),
            description=decision.get("description", ""),
            decision_type=decision.get("type", "general"),
            options=decision.get("options", [])
        )
        
        # 持久化存储
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO decision_history 
            (decision_id, user_id, decision_type, decision_data, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (decision_id, self.user_id, decision.get("type", "general"), 
              json.dumps(decision, ensure_ascii=False), datetime.now()))
        self.conn.commit()
        
        # 同步到知识图谱
        self._sync_decision_to_graph(decision)
        
        logger.info(f"已存储决策记录: {decision.get('title', decision_id)}")
    
    def retrieve_decision_history(
        self,
        decision_type: Optional[str] = None,
        limit: int = 10
    ) -> List[Dict]:
        """检索决策历史"""
        cursor = self.conn.cursor()
        
        if decision_type:
            cursor.execute("""
                SELECT decision_data FROM decision_history 
                WHERE user_id = ? AND decision_type = ?
                ORDER BY created_at DESC
                LIMIT ?
            """, (self.user_id, decision_type, limit))
        else:
            cursor.execute("""
                SELECT decision_data FROM decision_history 
                WHERE user_id = ?
                ORDER BY created_at DESC
                LIMIT ?
            """, (self.user_id, limit))
        
        return [json.loads(row[0]) for row in cursor.fetchall()]
    
    def _sync_decision_to_graph(self, decision: Dict):
        """同步决策到知识图谱"""
        # 添加决策节点
        node = self.knowledge_graph.add_node(
            name=decision.get("title", "决策"),
            node_type=NodeType.DECISION,
            description=decision.get("description", ""),
            attributes={
                "type": decision.get("type"),
                "status": decision.get("status", "pending")
            }
        )
        
        # 添加选项关联
        for option in decision.get("options", []):
            option_node = self.knowledge_graph.add_node(
                name=option[:50],
                node_type=NodeType.CONCEPT,
                description=f"选项: {option}"
            )
            self.knowledge_graph.add_edge(
                source_id=node.node_id,
                target_id=option_node.node_id,
                relation_type=RelationType.RELATES
            )
    
    # ==================== MemCube 3: 对话洞见 ====================
    
    def store_insight(
        self,
        title: str,
        content: str,
        insight_type: InsightType,
        related_topics: List[str] = None,
        priority: InsightPriority = InsightPriority.MEDIUM
    ):
        """存储对话洞见"""
        insight = self.conversation_cube.create_insight(
            title=title,
            content=content,
            insight_type=insight_type,
            related_topics=related_topics or [],
            priority=priority
        )
        
        # 持久化存储
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO conversation_insights 
            (insight_id, user_id, insight_type, insight_data, priority, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (insight.insight_id, self.user_id, insight.insight_type,
              json.dumps(insight.to_dict(), ensure_ascii=False), insight.priority, datetime.now()))
        self.conn.commit()
        
        logger.info(f"已存储洞见: {title}")
    
    def retrieve_insights(
        self,
        insight_type: InsightType = None,
        limit: int = 10
    ) -> List[Dict]:
        """检索对话洞见"""
        cursor = self.conn.cursor()
        
        if insight_type:
            cursor.execute("""
                SELECT insight_data FROM conversation_insights 
                WHERE user_id = ? AND insight_type = ?
                ORDER BY created_at DESC
                LIMIT ?
            """, (self.user_id, insight_type.value, limit))
        else:
            cursor.execute("""
                SELECT insight_data FROM conversation_insights 
                WHERE user_id = ?
                ORDER BY created_at DESC
                LIMIT ?
            """, (self.user_id, limit))
        
        return [json.loads(row[0]) for row in cursor.fetchall()]
    
    # ==================== MemCube 4: 知识图谱 ====================
    
    def add_knowledge_node(
        self,
        name: str,
        node_type: NodeType,
        description: str = "",
        attributes: Dict = None
    ):
        """添加知识节点"""
        node = self.knowledge_graph.add_node(
            name=name,
            node_type=node_type,
            description=description,
            attributes=attributes
        )
        
        # 持久化存储
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO knowledge_nodes 
            (node_id, user_id, node_type, node_data, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (node.node_id, self.user_id, node.node_type,
              json.dumps(node.to_dict(), ensure_ascii=False), datetime.now()))
        self.conn.commit()
        
        return node
    
    def add_knowledge_relation(
        self,
        source_name: str,
        target_name: str,
        relation_type: RelationType,
        description: str = ""
    ):
        """添加知识关系"""
        # 查找节点
        source = self.knowledge_graph.find_node_by_name(source_name)
        target = self.knowledge_graph.find_node_by_name(target_name)
        
        if source and target:
            edge = self.knowledge_graph.add_edge(
                source_id=source.node_id,
                target_id=target.node_id,
                relation_type=relation_type,
                description=description
            )
            
            if edge:
                # 持久化存储
                cursor = self.conn.cursor()
                cursor.execute("""
                    INSERT OR REPLACE INTO knowledge_edges 
                    (edge_id, user_id, source_id, target_id, relation_type, edge_data, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (edge.edge_id, self.user_id, source.node_id, target.node_id,
                      edge.relation_type, json.dumps(edge.to_dict(), ensure_ascii=False), datetime.now()))
                self.conn.commit()
                
                return edge
        
        return None
    
    def get_knowledge_subgraph(self, center_concept: str, depth: int = 2) -> Dict:
        """获取知识子图"""
        node = self.knowledge_graph.find_node_by_name(center_concept)
        if not node:
            return {"nodes": [], "edges": []}
        
        nodes, edges = self.knowledge_graph.get_subgraph(node.node_id, depth)
        
        return {
            "nodes": [n.to_dict() for n in nodes],
            "edges": [e.to_dict() for e in edges]
        }
    
    # ==================== 偏好学习 ====================
    
    def record_preference(
        self,
        category: PreferenceCategory,
        key: str,
        value: float
    ):
        """记录偏好"""
        self.preference_learning.record_preference(category, key, value)
        
        # 持久化存储
        cursor = self.conn.cursor()
        pref_key = f"{category.value}:{key}"
        cursor.execute("""
            INSERT OR REPLACE INTO preference_learning 
            (user_id, category, pref_key, pref_data, updated_at)
            VALUES (?, ?, ?, ?, ?)
        """, (self.user_id, category.value, key, 
              json.dumps({"value": value, "timestamp": datetime.now().isoformat()}), datetime.now()))
        self.conn.commit()
    
    def get_preference(self, category: PreferenceCategory, key: str, default: float = 0.5) -> float:
        """获取偏好"""
        return self.preference_learning.get_preference(category, key, default)
    
    # ==================== 语义检索 ====================
    
    def search_relevant_memories(self, query: str, top_k: int = 5, conversation_id: str = None) -> List[Dict]:
        """搜索相关记忆"""
        results = []
        
        # 优先使用 MemOS 检索
        if self.backend == "memos" and self.memos:
            try:
                memos_result = self.memos.search_memory(
                    query=query,
                    user_id=self.user_id,
                    conversation_id=conversation_id
                )
                if memos_result and "error" not in memos_result:
                    # 解析 MemOS 返回的记忆
                    memories = memos_result.get("memories", []) or memos_result.get("results", [])
                    for mem in memories[:top_k]:
                        results.append({
                            "type": "memos",
                            "data": mem,
                            "relevance": 0.9
                        })
                    logger.debug(f"MemOS 检索到 {len(results)} 条记忆")
                    if results:
                        return results[:top_k]
            except Exception as e:
                logger.warning(f"MemOS 检索失败，回退到本地搜索: {e}")
        
        # 本地搜索决策历史
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT decision_data FROM decision_history
            WHERE user_id = ? AND decision_data LIKE ?
            ORDER BY created_at DESC
            LIMIT ?
        """, (self.user_id, f"%{query}%", top_k))
        
        for row in cursor.fetchall():
            results.append({
                "type": "decision",
                "data": json.loads(row[0]),
                "relevance": 1.0
            })
        
        # 搜索洞见
        cursor.execute("""
            SELECT insight_data FROM conversation_insights
            WHERE user_id = ? AND insight_data LIKE ?
            ORDER BY created_at DESC
            LIMIT ?
        """, (self.user_id, f"%{query}%", top_k))
        
        for row in cursor.fetchall():
            results.append({
                "type": "insight",
                "data": json.loads(row[0]),
                "relevance": 0.8
            })
        
        # 搜索知识图谱
        graph_results = self.knowledge_graph.search_insights(query, top_k)
        for insight in graph_results:
            results.append({
                "type": "knowledge",
                "data": insight.to_dict(),
                "relevance": 0.6
            })
        
        return results[:top_k]
    
    def store_conversation_to_memos(
        self,
        messages: List[Dict],
        conversation_id: str = None
    ) -> bool:
        """
        存储原始对话到 MemOS
        
        Args:
            messages: 消息列表，格式: [{"role": "user/assistant", "content": "..."}]
            conversation_id: 会话ID
        
        Returns:
            是否存储成功
        """
        if self.backend != "memos" or not self.memos:
            return False
        
        try:
            result = self.memos.add_message(
                user_id=self.user_id,
                messages=messages,
                conversation_id=conversation_id
            )
            return "error" not in result
        except Exception as e:
            logger.error(f"存储对话到 MemOS 失败: {e}")
            return False
    
    # ==================== 数据导出/导入 ====================
    
    def export_all(self) -> Dict:
        """导出所有数据"""
        return {
            "user_id": self.user_id,
            "exported_at": datetime.now().isoformat(),
            "user_profile": self.retrieve_user_profile(),
            "decision_history": self.retrieve_decision_history(limit=100),
            "insights": self.retrieve_insights(limit=100),
            "knowledge_graph": self.knowledge_graph.to_dict(),
            "preferences": self.preference_learning.to_dict(),
            "cognitive_patterns": {
                k: v.to_dict() for k, v in self.cognitive_pattern_manager.patterns.items()
            },
            "growth_tracker": {
                "milestones": [m.to_dict() for m in self.growth_tracker.milestones]
            }
        }
    
    def import_all(self, data: Dict):
        """导入数据"""
        if data.get("user_profile"):
            self.store_user_profile(data["user_profile"])
        
        for decision in data.get("decision_history", []):
            self.store_decision_record(decision)
        
        # 其他数据导入...
        logger.info(f"已导入数据，用户: {self.user_id}")
    
    # ==================== 统计信息 ====================
    
    def get_statistics(self) -> Dict:
        """获取统计信息"""
        cursor = self.conn.cursor()
        
        stats = {
            "user_id": self.user_id,
            "backend": self.backend
        }
        
        # 决策数量
        cursor.execute("SELECT COUNT(*) FROM decision_history WHERE user_id = ?", (self.user_id,))
        stats["total_decisions"] = cursor.fetchone()[0]
        
        # 洞见数量
        cursor.execute("SELECT COUNT(*) FROM conversation_insights WHERE user_id = ?", (self.user_id,))
        stats["total_insights"] = cursor.fetchone()[0]
        
        # 知识节点数量
        cursor.execute("SELECT COUNT(*) FROM knowledge_nodes WHERE user_id = ?", (self.user_id,))
        stats["knowledge_nodes"] = cursor.fetchone()[0]
        
        # 知识关系数量
        cursor.execute("SELECT COUNT(*) FROM knowledge_edges WHERE user_id = ?", (self.user_id,))
        stats["knowledge_edges"] = cursor.fetchone()[0]
        
        # 图谱统计
        stats["graph_stats"] = self.knowledge_graph.get_statistics()
        
        return stats
    
    def close(self):
        """关闭连接"""
        if hasattr(self, 'conn'):
            self.conn.close()
        logger.info(f"已关闭记忆系统连接，用户: {self.user_id}")
