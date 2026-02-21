"""
多模型LLM客户端 - 支持Token监控和模型路由
"""
from typing import Optional, List, Dict, Generator, AsyncGenerator
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
import time
import asyncio

from openai import OpenAI
from anthropic import Anthropic

from config.llm_config import ModelProvider, ModelConfig, get_model_config
from config.settings import settings
from utils.logger import logger


@dataclass
class TokenUsage:
    """Token使用记录"""
    model: str
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    request_time: float = 0.0
    timestamp: datetime = field(default_factory=datetime.now)
    
    @property
    def cost_estimate(self) -> float:
        """估算成本（美元）"""
        # 简化的成本估算
        costs = {
            "gpt-4": 0.03 / 1000,  # $0.03 per 1K tokens
            "gpt-3.5": 0.0015 / 1000,
            "claude-3": 0.015 / 1000,
            "qwen-max": 0.002 / 1000,
            "glm-4": 0.001 / 1000,
        }
        rate = costs.get(self.model.split("-")[0], 0.001 / 1000)
        return self.total_tokens * rate


class TokenMonitor:
    """Token使用监控器"""
    
    def __init__(self):
        self.usage_history: List[TokenUsage] = []
        self.daily_limits: Dict[str, int] = {}  # model -> daily limit
        self.current_usage: Dict[str, int] = {}  # model -> today's usage
    
    def record_usage(self, usage: TokenUsage):
        """记录使用"""
        self.usage_history.append(usage)
        
        # 更新日使用量
        today = datetime.now().strftime("%Y-%m-%d")
        key = f"{usage.model}_{today}"
        self.current_usage[key] = self.current_usage.get(key, 0) + usage.total_tokens
    
    def get_daily_usage(self, model: str) -> int:
        """获取今日使用量"""
        today = datetime.now().strftime("%Y-%m-%d")
        key = f"{model}_{today}"
        return self.current_usage.get(key, 0)
    
    def get_total_cost(self, days: int = 7) -> float:
        """获取总成本"""
        cutoff = datetime.now().timestamp() - days * 24 * 3600
        return sum(
            u.cost_estimate for u in self.usage_history
            if u.timestamp.timestamp() > cutoff
        )
    
    def set_daily_limit(self, model: str, limit: int):
        """设置每日限额"""
        self.daily_limits[model] = limit
    
    def check_limit(self, model: str) -> bool:
        """检查是否超出限额"""
        if model not in self.daily_limits:
            return True
        return self.get_daily_usage(model) < self.daily_limits[model]
    
    def get_statistics(self) -> Dict:
        """获取统计信息"""
        if not self.usage_history:
            return {"total_requests": 0, "total_tokens": 0, "total_cost": 0}
        
        return {
            "total_requests": len(self.usage_history),
            "total_tokens": sum(u.total_tokens for u in self.usage_history),
            "total_cost": sum(u.cost_estimate for u in self.usage_history),
            "avg_request_time": sum(u.request_time for u in self.usage_history) / len(self.usage_history)
        }


class BaseLLMClient(ABC):
    """LLM客户端基类"""
    
    @abstractmethod
    def chat(self, messages: List[Dict], temperature: float = 0.7, **kwargs) -> str:
        """发送对话请求"""
        pass
    
    @abstractmethod
    def chat_stream(self, messages: List[Dict], temperature: float = 0.7, **kwargs) -> Generator[str, None, None]:
        """流式对话"""
        pass
    
    def chat_async(self, messages: List[Dict], temperature: float = 0.7, **kwargs) -> asyncio.Future:
        """异步对话（默认实现）"""
        loop = asyncio.get_event_loop()
        return loop.run_in_executor(None, self.chat, messages, temperature)


class OpenAIClient(BaseLLMClient):
    """OpenAI客户端"""
    
    def __init__(self, config: ModelConfig, token_monitor: TokenMonitor = None):
        client_kwargs = {"api_key": settings.OPENAI_API_KEY}
        if settings.OPENAI_BASE_URL:
            client_kwargs["base_url"] = settings.OPENAI_BASE_URL
        elif config.base_url:
            client_kwargs["base_url"] = config.base_url
        self.client = OpenAI(**client_kwargs)
        self.config = config
        self.token_monitor = token_monitor
    
    def chat(self, messages: List[Dict], temperature: float = 0.7, **kwargs) -> str:
        start_time = time.time()
        try:
            response = self.client.chat.completions.create(
                model=self.config.model_name,
                messages=messages,
                temperature=temperature,
                max_tokens=kwargs.get("max_tokens", self.config.max_tokens)
            )
            
            # 记录Token使用
            if self.token_monitor and hasattr(response, 'usage'):
                usage = TokenUsage(
                    model=self.config.model_name,
                    prompt_tokens=response.usage.prompt_tokens,
                    completion_tokens=response.usage.completion_tokens,
                    total_tokens=response.usage.total_tokens,
                    request_time=time.time() - start_time
                )
                self.token_monitor.record_usage(usage)
            
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"OpenAI API调用失败: {e}")
            raise
    
    def chat_stream(self, messages: List[Dict], temperature: float = 0.7, **kwargs) -> Generator[str, None, None]:
        try:
            stream = self.client.chat.completions.create(
                model=self.config.model_name,
                messages=messages,
                temperature=temperature,
                max_tokens=kwargs.get("max_tokens", self.config.max_tokens),
                stream=True
            )
            
            for chunk in stream:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
        except Exception as e:
            logger.error(f"OpenAI流式调用失败: {e}")
            raise


class AnthropicClient(BaseLLMClient):
    """Anthropic客户端"""
    
    def __init__(self, config: ModelConfig, token_monitor: TokenMonitor = None):
        client_kwargs = {"api_key": settings.ANTHROPIC_API_KEY}
        if settings.ANTHROPIC_BASE_URL:
            client_kwargs["base_url"] = settings.ANTHROPIC_BASE_URL
        self.client = Anthropic(**client_kwargs)
        self.config = config
        self.token_monitor = token_monitor
    
    def chat(self, messages: List[Dict], temperature: float = 0.7, **kwargs) -> str:
        start_time = time.time()
        try:
            # 提取system消息
            system_msg = ""
            chat_messages = []
            for msg in messages:
                if msg["role"] == "system":
                    system_msg = msg["content"]
                else:
                    chat_messages.append(msg)
            
            response = self.client.messages.create(
                model=self.config.model_name,
                system=system_msg,
                messages=chat_messages,
                temperature=temperature,
                max_tokens=kwargs.get("max_tokens", self.config.max_tokens)
            )
            
            # 记录Token使用
            if self.token_monitor and hasattr(response, 'usage'):
                usage = TokenUsage(
                    model=self.config.model_name,
                    prompt_tokens=response.usage.input_tokens,
                    completion_tokens=response.usage.output_tokens,
                    total_tokens=response.usage.input_tokens + response.usage.output_tokens,
                    request_time=time.time() - start_time
                )
                self.token_monitor.record_usage(usage)
            
            return response.content[0].text
        except Exception as e:
            logger.error(f"Anthropic API调用失败: {e}")
            raise
    
    def chat_stream(self, messages: List[Dict], temperature: float = 0.7, **kwargs) -> Generator[str, None, None]:
        try:
            system_msg = ""
            chat_messages = []
            for msg in messages:
                if msg["role"] == "system":
                    system_msg = msg["content"]
                else:
                    chat_messages.append(msg)
            
            with self.client.messages.stream(
                model=self.config.model_name,
                system=system_msg,
                messages=chat_messages,
                temperature=temperature,
                max_tokens=kwargs.get("max_tokens", self.config.max_tokens)
            ) as stream:
                for text in stream.text_stream:
                    yield text
        except Exception as e:
            logger.error(f"Anthropic流式调用失败: {e}")
            raise


class QwenClient(BaseLLMClient):
    """通义千问客户端"""
    
    def __init__(self, config: ModelConfig, token_monitor: TokenMonitor = None):
        self.api_key = settings.DASHSCOPE_API_KEY
        self.config = config
        self.token_monitor = token_monitor
    
    def chat(self, messages: List[Dict], temperature: float = 0.7, **kwargs) -> str:
        start_time = time.time()
        try:
            import dashscope
            from dashscope import Generation
            
            dashscope.api_key = self.api_key
            response = Generation.call(
                model=self.config.model_name,
                messages=messages,
                temperature=temperature,
                max_tokens=kwargs.get("max_tokens", self.config.max_tokens)
            )
            
            # 记录Token使用
            if self.token_monitor and hasattr(response, 'usage'):
                usage = TokenUsage(
                    model=self.config.model_name,
                    prompt_tokens=response.usage.get('input_tokens', 0),
                    completion_tokens=response.usage.get('output_tokens', 0),
                    total_tokens=response.usage.get('total_tokens', 0),
                    request_time=time.time() - start_time
                )
                self.token_monitor.record_usage(usage)
            
            return response.output.choices[0].message.content
        except Exception as e:
            logger.error(f"通义千问API调用失败: {e}")
            raise
    
    def chat_stream(self, messages: List[Dict], temperature: float = 0.7, **kwargs) -> Generator[str, None, None]:
        try:
            import dashscope
            from dashscope import Generation
            
            dashscope.api_key = self.api_key
            responses = Generation.call(
                model=self.config.model_name,
                messages=messages,
                temperature=temperature,
                max_tokens=kwargs.get("max_tokens", self.config.max_tokens),
                stream=True
            )
            
            for response in responses:
                if response.output.choices[0].message.content:
                    yield response.output.choices[0].message.content
        except Exception as e:
            logger.error(f"通义千问流式调用失败: {e}")
            raise


class GLMClient(BaseLLMClient):
    """智谱GLM客户端"""
    
    def __init__(self, config: ModelConfig, token_monitor: TokenMonitor = None):
        from zhipuai import ZhipuAI
        self.client = ZhipuAI(api_key=settings.ZHIPU_API_KEY)
        self.config = config
        self.token_monitor = token_monitor
    
    def chat(self, messages: List[Dict], temperature: float = 0.7, **kwargs) -> str:
        start_time = time.time()
        try:
            response = self.client.chat.completions.create(
                model=self.config.model_name,
                messages=messages,
                temperature=temperature,
                max_tokens=kwargs.get("max_tokens", self.config.max_tokens)
            )
            
            # 记录Token使用
            if self.token_monitor and hasattr(response, 'usage'):
                usage = TokenUsage(
                    model=self.config.model_name,
                    prompt_tokens=response.usage.prompt_tokens,
                    completion_tokens=response.usage.completion_tokens,
                    total_tokens=response.usage.total_tokens,
                    request_time=time.time() - start_time
                )
                self.token_monitor.record_usage(usage)
            
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"智谱GLM API调用失败: {e}")
            raise
    
    def chat_stream(self, messages: List[Dict], temperature: float = 0.7, **kwargs) -> Generator[str, None, None]:
        try:
            response = self.client.chat.completions.create(
                model=self.config.model_name,
                messages=messages,
                temperature=temperature,
                max_tokens=kwargs.get("max_tokens", self.config.max_tokens),
                stream=True
            )
            
            for chunk in response:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
        except Exception as e:
            logger.error(f"智谱GLM流式调用失败: {e}")
            raise


class DeepSeekClient(BaseLLMClient):
    """DeepSeek客户端 (OpenAI兼容API)"""
    
    def __init__(self, config: ModelConfig, token_monitor: TokenMonitor = None):
        client_kwargs = {"api_key": settings.DEEPSEEK_API_KEY}
        if settings.DEEPSEEK_BASE_URL:
            client_kwargs["base_url"] = settings.DEEPSEEK_BASE_URL
        elif config.base_url:
            client_kwargs["base_url"] = config.base_url
        self.client = OpenAI(**client_kwargs)
        self.config = config
        self.token_monitor = token_monitor
    
    def chat(self, messages: List[Dict], temperature: float = 0.7, **kwargs) -> str:
        start_time = time.time()
        try:
            response = self.client.chat.completions.create(
                model=self.config.model_name,
                messages=messages,
                temperature=temperature,
                max_tokens=kwargs.get("max_tokens", self.config.max_tokens)
            )
            
            # 记录Token使用
            if self.token_monitor and hasattr(response, 'usage'):
                usage = TokenUsage(
                    model=self.config.model_name,
                    prompt_tokens=response.usage.prompt_tokens,
                    completion_tokens=response.usage.completion_tokens,
                    total_tokens=response.usage.total_tokens,
                    request_time=time.time() - start_time
                )
                self.token_monitor.record_usage(usage)
            
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"DeepSeek API调用失败: {e}")
            raise
    
    def chat_stream(self, messages: List[Dict], temperature: float = 0.7, **kwargs) -> Generator[str, None, None]:
        try:
            stream = self.client.chat.completions.create(
                model=self.config.model_name,
                messages=messages,
                temperature=temperature,
                max_tokens=kwargs.get("max_tokens", self.config.max_tokens),
                stream=True
            )
            
            for chunk in stream:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
        except Exception as e:
            logger.error(f"DeepSeek流式调用失败: {e}")
            raise


class ModelRouter:
    """模型路由器"""
    
    def __init__(self):
        # 模型优先级配置
        self.priority_order = ["gpt-4", "claude-3", "qwen-max", "glm-4", "gpt-3.5"]
        self.fallback_chain: Dict[str, List[str]] = {
            "gpt-4": ["claude-3", "qwen-max", "glm-4"],
            "claude-3": ["gpt-4", "qwen-max"],
            "qwen-max": ["glm-4", "gpt-3.5"],
            "glm-4": ["gpt-3.5", "qwen-max"],
            "gpt-3.5": ["glm-4", "qwen-max"]
        }
        self.failed_models: Dict[str, datetime] = {}  # 记录失败的模型
    
    def select_model(
        self,
        preferred: str = None,
        task_type: str = "general",
        token_monitor: TokenMonitor = None
    ) -> str:
        """选择最佳模型"""
        # 检查偏好模型
        if preferred:
            config = get_model_config(preferred)
            if config:
                # 检查是否可用
                if token_monitor and not token_monitor.check_limit(preferred):
                    logger.warning(f"模型 {preferred} 已达每日限额")
                elif preferred not in self._get_recently_failed():
                    return preferred
        
        # 根据任务类型选择
        if task_type == "complex":
            # 复杂任务优先使用高级模型
            for model in ["gpt-4", "claude-3", "qwen-max"]:
                if get_model_config(model) and model not in self._get_recently_failed():
                    if token_monitor is None or token_monitor.check_limit(model):
                        return model
        elif task_type == "fast":
            # 快速响应优先使用轻量模型
            for model in ["gpt-3.5", "glm-4"]:
                if get_model_config(model) and model not in self._get_recently_failed():
                    if token_monitor is None or token_monitor.check_limit(model):
                        return model
        
        # 默认按优先级选择
        for model in self.priority_order:
            if get_model_config(model) and model not in self._get_recently_failed():
                if token_monitor is None or token_monitor.check_limit(model):
                    return model
        
        # 如果所有模型都失败，清除失败记录重试
        self.failed_models.clear()
        return self.priority_order[0]
    
    def mark_failure(self, model: str):
        """标记模型失败"""
        self.failed_models[model] = datetime.now()
        logger.warning(f"模型 {model} 标记为失败状态")
    
    def _get_recently_failed(self, minutes: int = 5) -> List[str]:
        """获取最近失败的模型"""
        cutoff = datetime.now().timestamp() - minutes * 60
        return [
            model for model, fail_time in self.failed_models.items()
            if fail_time.timestamp() > cutoff
        ]
    
    def get_fallback(self, model: str) -> Optional[str]:
        """获取降级模型"""
        chain = self.fallback_chain.get(model, [])
        for fallback in chain:
            if fallback not in self._get_recently_failed():
                if get_model_config(fallback):
                    return fallback
        return None


class LLMClient:
    """LLM客户端工厂"""
    
    _clients: Dict[str, BaseLLMClient] = {}
    _token_monitor: TokenMonitor = None
    _model_router: ModelRouter = None
    
    @classmethod
    def initialize(cls, enable_monitor: bool = True):
        """初始化"""
        if enable_monitor:
            cls._token_monitor = TokenMonitor()
        cls._model_router = ModelRouter()
    
    @classmethod
    def get_client(cls, model_key: str) -> BaseLLMClient:
        """获取或创建LLM客户端"""
        if model_key in cls._clients:
            return cls._clients[model_key]
        
        config = get_model_config(model_key)
        if not config:
            raise ValueError(f"不支持的模型: {model_key}")
        
        # 根据提供商创建对应客户端
        if config.provider == ModelProvider.OPENAI:
            client = OpenAIClient(config, cls._token_monitor)
        elif config.provider == ModelProvider.ANTHROPIC:
            client = AnthropicClient(config, cls._token_monitor)
        elif config.provider == ModelProvider.QWEN:
            client = QwenClient(config, cls._token_monitor)
        elif config.provider == ModelProvider.GLM:
            client = GLMClient(config, cls._token_monitor)
        elif config.provider == ModelProvider.DEEPSEEK:
            client = DeepSeekClient(config, cls._token_monitor)
        elif config.provider == ModelProvider.LOCAL:
            # 本地模型使用 OpenAI 兼容客户端
            client = OpenAIClient(config, cls._token_monitor)
        else:
            raise ValueError(f"不支持的提供商: {config.provider}")
        
        cls._clients[model_key] = client
        return client
    
    @classmethod
    def chat(
        cls,
        messages: List[Dict],
        model_key: str = None,
        temperature: float = 0.7,
        task_type: str = "general",
        **kwargs
    ) -> str:
        """发送对话请求（支持自动降级）"""
        if cls._model_router is None:
            cls.initialize()
        
        # 选择模型
        selected_model = cls._model_router.select_model(
            preferred=model_key,
            task_type=task_type,
            token_monitor=cls._token_monitor
        )
        
        try:
            client = cls.get_client(selected_model)
            return client.chat(messages, temperature, **kwargs)
        except Exception as e:
            # 尝试降级
            logger.error(f"模型 {selected_model} 调用失败: {e}")
            cls._model_router.mark_failure(selected_model)
            
            fallback = cls._model_router.get_fallback(selected_model)
            if fallback:
                logger.info(f"降级到模型 {fallback}")
                client = cls.get_client(fallback)
                return client.chat(messages, temperature, **kwargs)
            
            raise
    
    @classmethod
    def chat_stream(
        cls,
        messages: List[Dict],
        model_key: str = None,
        temperature: float = 0.7,
        **kwargs
    ) -> Generator[str, None, None]:
        """流式对话"""
        if cls._model_router is None:
            cls.initialize()
        
        selected_model = cls._model_router.select_model(
            preferred=model_key,
            token_monitor=cls._token_monitor
        )
        
        client = cls.get_client(selected_model)
        yield from client.chat_stream(messages, temperature, **kwargs)
    
    @classmethod
    def get_token_statistics(cls) -> Dict:
        """获取Token统计"""
        if cls._token_monitor:
            return cls._token_monitor.get_statistics()
        return {}
    
    @classmethod
    def set_daily_limit(cls, model: str, limit: int):
        """设置每日Token限额"""
        if cls._token_monitor is None:
            cls.initialize()
        cls._token_monitor.set_daily_limit(model, limit)
