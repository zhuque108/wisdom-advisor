"""
MemCube 4: 知识图谱库
图结构存储概念节点和关系边
"""
from typing import Dict, List, Optional, Set, Tuple
from datetime import datetime
from pydantic import BaseModel, Field
from enum import Enum
from collections import defaultdict
import json


class NodeType(Enum):
    """节点类型"""
    CONCEPT = "concept"        # 概念
    PERSON = "person"          # 人物
    SKILL = "skill"            # 技能
    GOAL = "goal"              # 目标
    VALUE = "value"            # 价值观
    EVENT = "event"            # 事件
    DECISION = "decision"      # 决策
    RESOURCE = "resource"      # 资源


class RelationType(Enum):
    """关系类型"""
    CAUSES = "causes"          # 因果关系
    REQUIRES = "requires"      # 需要关系
    SUPPORTS = "supports"      # 支持关系
    CONFLICTS = "conflicts"    # 冲突关系
    RELATES = "relates"        # 相似关系
    PART_OF = "part_of"        # 组成关系
    PRECEDES = "precedes"      # 前置关系
    ENHANCES = "enhances"      # 增强关系


class KnowledgeNode(BaseModel):
    """知识节点"""
    node_id: str
    user_id: str
    
    # 基本信息
    name: str
    node_type: NodeType
    description: str = ""
    
    # 属性
    attributes: Dict = Field(default_factory=dict)
    
    # 统计信息
    importance: float = 0.5  # 0-1
    access_count: int = 0
    last_accessed: Optional[datetime] = None
    
    # 时间信息
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    
    class Config:
        use_enum_values = True
    
    def to_dict(self) -> Dict:
        return self.model_dump(mode='json')
    
    def access(self):
        """记录访问"""
        self.access_count += 1
        self.last_accessed = datetime.now()


class KnowledgeEdge(BaseModel):
    """知识边（关系）"""
    edge_id: str
    user_id: str
    
    # 连接
    source_id: str
    target_id: str
    relation_type: RelationType
    
    # 关系属性
    strength: float = 0.5  # 0-1，关系强度
    confidence: float = 0.5  # 0-1，置信度
    
    # 描述
    description: str = ""
    evidence: List[str] = Field(default_factory=list)  # 证据/来源
    
    # 时间信息
    created_at: datetime = Field(default_factory=datetime.now)
    
    class Config:
        use_enum_values = True
    
    def to_dict(self) -> Dict:
        return self.model_dump(mode='json')


class KnowledgeGraph:
    """知识图谱 - MemCube 4"""
    
    def __init__(self, user_id: str):
        self.user_id = user_id
        self.nodes: Dict[str, KnowledgeNode] = {}
        self.edges: Dict[str, KnowledgeEdge] = {}
        
        # 索引
        self._outgoing: Dict[str, Set[str]] = defaultdict(set)  # node_id -> edge_ids
        self._incoming: Dict[str, Set[str]] = defaultdict(set)  # node_id -> edge_ids
        self._type_index: Dict[str, Set[str]] = defaultdict(set)  # type -> node_ids
    
    # ==================== 节点操作 ====================
    
    def add_node(
        self,
        name: str,
        node_type: NodeType,
        description: str = "",
        attributes: Dict = None,
        importance: float = 0.5
    ) -> KnowledgeNode:
        """添加节点"""
        # 检查是否已存在同名同类型节点
        for node in self.nodes.values():
            if node.name == name and node.node_type == node_type:
                node.access()
                return node
        
        node = KnowledgeNode(
            node_id=f"node_{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            user_id=self.user_id,
            name=name,
            node_type=node_type,
            description=description,
            attributes=attributes or {},
            importance=importance
        )
        
        self.nodes[node.node_id] = node
        self._type_index[node.node_type if isinstance(node.node_type, str) else node.node_type.value].add(node.node_id)
        
        return node
    
    def get_node(self, node_id: str) -> Optional[KnowledgeNode]:
        """获取节点"""
        if node_id in self.nodes:
            self.nodes[node_id].access()
            return self.nodes[node_id]
        return None
    
    def find_node_by_name(self, name: str, node_type: NodeType = None) -> Optional[KnowledgeNode]:
        """按名称查找节点"""
        for node in self.nodes.values():
            if node.name == name:
                if node_type is None or node.node_type == node_type:
                    node.access()
                    return node
        return None
    
    def get_nodes_by_type(self, node_type: NodeType) -> List[KnowledgeNode]:
        """按类型获取节点"""
        type_key = node_type if isinstance(node_type, str) else node_type.value
        node_ids = self._type_index.get(type_key, set())
        return [self.nodes[nid] for nid in node_ids if nid in self.nodes]
    
    def update_node(self, node_id: str, **kwargs) -> Optional[KnowledgeNode]:
        """更新节点"""
        if node_id not in self.nodes:
            return None
        
        node = self.nodes[node_id]
        for key, value in kwargs.items():
            if hasattr(node, key):
                setattr(node, key, value)
        node.updated_at = datetime.now()
        return node
    
    # ==================== 边操作 ====================
    
    def add_edge(
        self,
        source_id: str,
        target_id: str,
        relation_type: RelationType,
        strength: float = 0.5,
        confidence: float = 0.5,
        description: str = "",
        evidence: List[str] = None
    ) -> Optional[KnowledgeEdge]:
        """添加边（关系）"""
        # 检查节点是否存在
        if source_id not in self.nodes or target_id not in self.nodes:
            return None
        
        # 检查是否已存在相同关系
        for edge_id in self._outgoing[source_id]:
            edge = self.edges[edge_id]
            if edge.target_id == target_id and edge.relation_type == relation_type:
                return edge
        
        edge = KnowledgeEdge(
            edge_id=f"edge_{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            user_id=self.user_id,
            source_id=source_id,
            target_id=target_id,
            relation_type=relation_type,
            strength=strength,
            confidence=confidence,
            description=description,
            evidence=evidence or []
        )
        
        self.edges[edge.edge_id] = edge
        self._outgoing[source_id].add(edge.edge_id)
        self._incoming[target_id].add(edge.edge_id)
        
        return edge
    
    def get_outgoing_edges(self, node_id: str, relation_type: RelationType = None) -> List[KnowledgeEdge]:
        """获取节点的出边"""
        edge_ids = self._outgoing.get(node_id, set())
        edges = [self.edges[eid] for eid in edge_ids if eid in self.edges]
        
        if relation_type:
            edges = [e for e in edges if e.relation_type == relation_type]
        
        return edges
    
    def get_incoming_edges(self, node_id: str, relation_type: RelationType = None) -> List[KnowledgeEdge]:
        """获取节点的入边"""
        edge_ids = self._incoming.get(node_id, set())
        edges = [self.edges[eid] for eid in edge_ids if eid in self.edges]
        
        if relation_type:
            edges = [e for e in edges if e.relation_type == relation_type]
        
        return edges
    
    # ==================== 图查询 ====================
    
    def find_path(
        self,
        start_id: str,
        end_id: str,
        max_depth: int = 5
    ) -> List[List[str]]:
        """查找两节点间的路径（BFS）"""
        if start_id not in self.nodes or end_id not in self.nodes:
            return []
        
        paths = []
        queue = [(start_id, [start_id])]
        visited = set()
        
        while queue and len(paths) < 10:
            current, path = queue.pop(0)
            
            if len(path) > max_depth:
                continue
            
            if current == end_id:
                paths.append(path)
                continue
            
            if current in visited:
                continue
            visited.add(current)
            
            # 扩展邻居
            for edge in self.get_outgoing_edges(current):
                if edge.target_id not in visited:
                    queue.append((edge.target_id, path + [edge.target_id]))
        
        return paths
    
    def get_neighbors(self, node_id: str, depth: int = 1) -> Set[str]:
        """获取邻居节点"""
        if node_id not in self.nodes:
            return set()
        
        neighbors = set()
        current_level = {node_id}
        
        for _ in range(depth):
            next_level = set()
            for nid in current_level:
                for edge in self.get_outgoing_edges(nid):
                    next_level.add(edge.target_id)
                for edge in self.get_incoming_edges(nid):
                    next_level.add(edge.source_id)
            neighbors.update(next_level)
            current_level = next_level
        
        neighbors.discard(node_id)
        return neighbors
    
    def get_subgraph(self, center_id: str, depth: int = 2) -> Tuple[List[KnowledgeNode], List[KnowledgeEdge]]:
        """获取子图"""
        if center_id not in self.nodes:
            return [], []
        
        # 获取节点
        node_ids = {center_id}
        current_level = {center_id}
        
        for _ in range(depth):
            next_level = set()
            for nid in current_level:
                for edge in self.get_outgoing_edges(nid):
                    next_level.add(edge.target_id)
                for edge in self.get_incoming_edges(nid):
                    next_level.add(edge.source_id)
            node_ids.update(next_level)
            current_level = next_level
        
        nodes = [self.nodes[nid] for nid in node_ids if nid in self.nodes]
        
        # 获取边
        edges = []
        for nid in node_ids:
            edges.extend(self.get_outgoing_edges(nid))
        
        return nodes, edges
    
    def find_related_concepts(self, concept: str, limit: int = 5) -> List[Tuple[KnowledgeNode, float]]:
        """查找相关概念"""
        node = self.find_node_by_name(concept, NodeType.CONCEPT)
        if not node:
            return []
        
        related = []
        
        # 通过关系查找
        for edge in self.get_outgoing_edges(node.node_id):
            target = self.nodes.get(edge.target_id)
            if target:
                score = edge.strength * edge.confidence
                related.append((target, score))
        
        for edge in self.get_incoming_edges(node.node_id):
            source = self.nodes.get(edge.source_id)
            if source:
                score = edge.strength * edge.confidence
                related.append((source, score))
        
        # 按分数排序
        related.sort(key=lambda x: x[1], reverse=True)
        return related[:limit]
    
    # ==================== 图分析 ====================
    
    def get_importance_ranking(self, limit: int = 10) -> List[KnowledgeNode]:
        """获取重要性排名"""
        # 综合重要性 = 初始重要性 + 访问权重 + 连接度权重
        scored_nodes = []
        for node in self.nodes.values():
            connection_score = len(self.get_outgoing_edges(node.node_id)) + len(self.get_incoming_edges(node.node_id))
            access_score = min(node.access_count / 10, 1.0)
            total_score = node.importance * 0.5 + access_score * 0.3 + (connection_score / 20) * 0.2
            scored_nodes.append((node, total_score))
        
        scored_nodes.sort(key=lambda x: x[1], reverse=True)
        return [n for n, s in scored_nodes[:limit]]
    
    def detect_communities(self) -> List[Set[str]]:
        """检测社区（简单的连通分量）"""
        visited = set()
        communities = []
        
        for node_id in self.nodes:
            if node_id in visited:
                continue
            
            # BFS获取连通分量
            community = set()
            queue = [node_id]
            
            while queue:
                current = queue.pop(0)
                if current in visited:
                    continue
                visited.add(current)
                community.add(current)
                
                for edge in self.get_outgoing_edges(current):
                    if edge.target_id not in visited:
                        queue.append(edge.target_id)
                for edge in self.get_incoming_edges(current):
                    if edge.source_id not in visited:
                        queue.append(edge.source_id)
            
            if community:
                communities.append(community)
        
        return communities
    
    def get_statistics(self) -> Dict:
        """获取图统计信息"""
        node_types = defaultdict(int)
        for node in self.nodes.values():
            t = node.node_type if isinstance(node.node_type, str) else node.node_type.value
            node_types[t] += 1
        
        relation_types = defaultdict(int)
        for edge in self.edges.values():
            r = edge.relation_type if isinstance(edge.relation_type, str) else edge.relation_type.value
            relation_types[r] += 1
        
        return {
            "total_nodes": len(self.nodes),
            "total_edges": len(self.edges),
            "node_types": dict(node_types),
            "relation_types": dict(relation_types),
            "communities": len(self.detect_communities()),
            "avg_connections": len(self.edges) * 2 / max(len(self.nodes), 1)
        }
    
    def search_insights(self, query: str, limit: int = 5) -> List[KnowledgeNode]:
        """搜索相关节点"""
        results = []
        query_lower = query.lower()
        
        for node in self.nodes.values():
            score = 0
            # 搜索名称
            if query_lower in node.name.lower():
                score += 2.0
            # 搜索描述
            if query_lower in node.description.lower():
                score += 1.0
            # 搜索属性
            for key, value in node.attributes.items():
                if isinstance(value, str) and query_lower in value.lower():
                    score += 0.5
            
            if score > 0:
                results.append((node, score))
        
        # 按分数排序
        results.sort(key=lambda x: x[1], reverse=True)
        return [n for n, s in results[:limit]]
    
    # ==================== 序列化 ====================
    
    def to_dict(self) -> Dict:
        """导出为字典"""
        return {
            "user_id": self.user_id,
            "nodes": {nid: n.to_dict() for nid, n in self.nodes.items()},
            "edges": {eid: e.to_dict() for eid, e in self.edges.items()}
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'KnowledgeGraph':
        """从字典导入"""
        graph = cls(user_id=data["user_id"])
        
        for nid, ndata in data.get("nodes", {}).items():
            node = KnowledgeNode(**ndata)
            graph.nodes[nid] = node
            type_key = node.node_type if isinstance(node.node_type, str) else node.node_type.value
            graph._type_index[type_key].add(nid)
        
        for eid, edata in data.get("edges", {}).items():
            edge = KnowledgeEdge(**edata)
            graph.edges[eid] = edge
            graph._outgoing[edge.source_id].add(eid)
            graph._incoming[edge.target_id].add(eid)
        
        return graph
