"""
MemOS API 客户端
基于官方文档: https://memos-dashboard.openmem.net/cn/quickstart/
"""
import os
import json
import requests
from typing import Dict, List, Optional
from datetime import datetime

from utils.logger import logger


class MemOSClient:
    """MemOS API 客户端"""
    
    def __init__(self, api_key: str, base_url: str):
        self.api_key = api_key
        self.base_url = base_url.rstrip('/')
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Token {api_key}"
        }
    
    def add_message(
        self,
        user_id: str,
        messages: List[Dict],
        conversation_id: Optional[str] = None
    ) -> Dict:
        """
        存储原始对话到 MemOS
        
        Args:
            user_id: 用户ID
            messages: 消息列表，格式: [{"role": "user/assistant", "content": "..."}]
            conversation_id: 会话ID（可选）
        
        Returns:
            API 响应结果
        """
        data = {
            "user_id": user_id,
            "messages": messages
        }
        
        if conversation_id:
            data["conversation_id"] = conversation_id
        
        url = f"{self.base_url}/add/message"
        
        try:
            response = requests.post(
                url=url,
                headers=self.headers,
                data=json.dumps(data),
                timeout=30
            )
            result = response.json()
            logger.debug(f"MemOS add_message 成功: {result}")
            return result
        except Exception as e:
            logger.error(f"MemOS add_message 失败: {e}")
            return {"error": str(e)}
    
    def search_memory(
        self,
        query: str,
        user_id: str,
        conversation_id: Optional[str] = None
    ) -> Dict:
        """
        检索相关记忆
        
        Args:
            query: 查询文本
            user_id: 用户ID
            conversation_id: 会话ID（可选）
        
        Returns:
            API 响应结果，包含相关记忆
        """
        data = {
            "query": query,
            "user_id": user_id
        }
        
        if conversation_id:
            data["conversation_id"] = conversation_id
        
        url = f"{self.base_url}/search/memory"
        
        try:
            response = requests.post(
                url=url,
                headers=self.headers,
                data=json.dumps(data),
                timeout=30
            )
            result = response.json()
            logger.debug(f"MemOS search_memory 成功")
            return result
        except Exception as e:
            logger.error(f"MemOS search_memory 失败: {e}")
            return {"error": str(e)}
    
    def test_connection(self) -> bool:
        """测试连接是否正常"""
        try:
            # 使用一个简单的搜索请求测试连接
            data = {
                "query": "test",
                "user_id": "test_connection"
            }
            url = f"{self.base_url}/search/memory"
            response = requests.post(
                url=url,
                headers=self.headers,
                data=json.dumps(data),
                timeout=10
            )
            return response.status_code == 200
        except Exception as e:
            logger.error(f"MemOS 连接测试失败: {e}")
            return False
