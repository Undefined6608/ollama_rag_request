"""
Ollama大语言模型服务
"""
import asyncio
import json
import time
from typing import AsyncIterator, Dict, List, Optional, Union

import httpx
from loguru import logger

from backend.core.config import settings


class OllamaService:
    """Ollama服务类"""
    
    def __init__(self):
        self.base_url = settings.OLLAMA_BASE_URL
        self.timeout = settings.OLLAMA_TIMEOUT
        self.default_model = settings.OLLAMA_MODEL
        
    async def _make_request(
        self, 
        method: str, 
        endpoint: str, 
        **kwargs
    ) -> Union[Dict, List]:
        """发送HTTP请求"""
        url = f"{self.base_url}{endpoint}"
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                response = await client.request(method, url, **kwargs)
                response.raise_for_status()
                
                if response.headers.get("content-type", "").startswith("application/json"):
                    return response.json()
                else:
                    return {"text": response.text}
                    
            except httpx.RequestError as e:
                logger.error(f"Ollama请求错误: {e}")
                raise Exception(f"Ollama服务连接失败: {e}")
            except httpx.HTTPStatusError as e:
                logger.error(f"Ollama HTTP错误: {e}")
                raise Exception(f"Ollama服务错误: {e.response.status_code}")
    
    async def list_models(self) -> List[Dict]:
        """获取可用模型列表"""
        try:
            result = await self._make_request("GET", "/api/tags")
            return result.get("models", [])
        except Exception as e:
            logger.error(f"获取模型列表失败: {e}")
            return []
    
    async def model_info(self, model_name: str) -> Optional[Dict]:
        """获取模型信息"""
        try:
            data = {"name": model_name}
            result = await self._make_request("POST", "/api/show", json=data)
            return result
        except Exception as e:
            logger.error(f"获取模型信息失败: {e}")
            return None
    
    async def pull_model(self, model_name: str) -> bool:
        """拉取模型"""
        try:
            data = {"name": model_name}
            await self._make_request("POST", "/api/pull", json=data)
            return True
        except Exception as e:
            logger.error(f"拉取模型失败: {e}")
            return False
    
    async def delete_model(self, model_name: str) -> bool:
        """删除模型"""
        try:
            data = {"name": model_name}
            await self._make_request("DELETE", "/api/delete", json=data)
            return True
        except Exception as e:
            logger.error(f"删除模型失败: {e}")
            return False
    
    async def generate_completion(
        self,
        prompt: str,
        model: Optional[str] = None,
        system: Optional[str] = None,
        context: Optional[List[int]] = None,
        stream: bool = False,
        **kwargs
    ) -> Union[Dict, AsyncIterator[Dict]]:
        """生成文本补全"""
        model = model or self.default_model
        
        data = {
            "model": model,
            "prompt": prompt,
            "stream": stream,
            **kwargs
        }
        
        if system:
            data["system"] = system
        if context:
            data["context"] = context
            
        try:
            if stream:
                return self._stream_generate(data)
            else:
                result = await self._make_request("POST", "/api/generate", json=data)
                return result
                
        except Exception as e:
            logger.error(f"生成补全失败: {e}")
            raise
    
    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        stream: bool = False,
        **kwargs
    ) -> Union[Dict, AsyncIterator[Dict]]:
        """聊天补全"""
        model = model or self.default_model
        
        data = {
            "model": model,
            "messages": messages,
            "stream": stream,
            **kwargs
        }
        
        try:
            if stream:
                return self._stream_chat(data)
            else:
                result = await self._make_request("POST", "/api/chat", json=data)
                return result
                
        except Exception as e:
            logger.error(f"聊天补全失败: {e}")
            raise
    
    async def _stream_generate(self, data: Dict) -> AsyncIterator[Dict]:
        """流式生成"""
        url = f"{self.base_url}/api/generate"
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                async with client.stream("POST", url, json=data) as response:
                    response.raise_for_status()
                    
                    async for line in response.aiter_lines():
                        if line.strip():
                            try:
                                chunk = json.loads(line)
                                yield chunk
                            except json.JSONDecodeError:
                                continue
                                
            except Exception as e:
                logger.error(f"流式生成失败: {e}")
                raise
    
    async def _stream_chat(self, data: Dict) -> AsyncIterator[Dict]:
        """流式聊天"""
        url = f"{self.base_url}/api/chat"
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                async with client.stream("POST", url, json=data) as response:
                    response.raise_for_status()
                    
                    async for line in response.aiter_lines():
                        if line.strip():
                            try:
                                chunk = json.loads(line)
                                yield chunk
                            except json.JSONDecodeError:
                                continue
                                
            except Exception as e:
                logger.error(f"流式聊天失败: {e}")
                raise
    
    async def generate_embeddings(
        self, 
        text: Union[str, List[str]], 
        model: Optional[str] = None
    ) -> List[List[float]]:
        """生成文本嵌入（如果模型支持）"""
        model = model or self.default_model
        
        if isinstance(text, str):
            text = [text]
        
        embeddings = []
        for t in text:
            try:
                data = {
                    "model": model,
                    "prompt": t
                }
                result = await self._make_request("POST", "/api/embeddings", json=data)
                if "embedding" in result:
                    embeddings.append(result["embedding"])
                else:
                    logger.warning(f"模型 {model} 不支持嵌入生成")
                    embeddings.append([])
            except Exception as e:
                logger.error(f"生成嵌入失败: {e}")
                embeddings.append([])
        
        return embeddings
    
    async def health_check(self) -> bool:
        """健康检查"""
        try:
            await self._make_request("GET", "/api/tags")
            return True
        except Exception:
            return False
    
    async def get_model_status(self, model_name: str) -> Dict:
        """获取模型状态"""
        try:
            models = await self.list_models()
            for model in models:
                if model.get("name") == model_name:
                    return {
                        "name": model.get("name"),
                        "size": model.get("size", 0),
                        "digest": model.get("digest", ""),
                        "modified_at": model.get("modified_at", ""),
                        "status": "available"
                    }
            
            return {
                "name": model_name,
                "status": "not_found"
            }
            
        except Exception as e:
            logger.error(f"获取模型状态失败: {e}")
            return {
                "name": model_name,
                "status": "error",
                "error": str(e)
            }
    
    def format_messages_for_prompt(self, messages: List[Dict[str, str]]) -> str:
        """将消息列表格式化为提示词"""
        formatted = []
        
        for msg in messages:
            role = msg.get("role", "")
            content = msg.get("content", "")
            
            if role == "system":
                formatted.append(f"系统: {content}")
            elif role == "user":
                formatted.append(f"用户: {content}")
            elif role == "assistant":
                formatted.append(f"助手: {content}")
        
        return "\n\n".join(formatted)
    
    async def validate_model(self, model_name: str) -> bool:
        """验证模型是否可用"""
        try:
            models = await self.list_models()
            model_names = [model.get("name", "") for model in models]
            return model_name in model_names
        except Exception:
            return False
