"""
向量数据库服务
"""
import uuid
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Tuple

from loguru import logger
from qdrant_client import QdrantClient
from qdrant_client.http import models
from qdrant_client.http.models import Distance, VectorParams

from backend.core.config import settings, VectorDBConfig


class VectorServiceBase(ABC):
    """向量服务基类"""
    
    @abstractmethod
    async def create_collection(
        self, 
        collection_name: str, 
        vector_dimension: int,
        distance_metric: str = "cosine"
    ) -> bool:
        """创建集合"""
        pass
    
    @abstractmethod
    async def delete_collection(self, collection_name: str) -> bool:
        """删除集合"""
        pass
    
    @abstractmethod
    async def insert_vectors(
        self,
        collection_name: str,
        vectors: List[List[float]],
        payloads: List[Dict],
        ids: Optional[List[str]] = None
    ) -> List[str]:
        """插入向量"""
        pass
    
    @abstractmethod
    async def search_vectors(
        self,
        collection_name: str,
        query_vector: List[float],
        top_k: int = 5,
        score_threshold: Optional[float] = None,
        filter_conditions: Optional[Dict] = None
    ) -> List[Dict]:
        """搜索向量"""
        pass
    
    @abstractmethod
    async def delete_vectors(
        self,
        collection_name: str,
        ids: List[str]
    ) -> bool:
        """删除向量"""
        pass
    
    @abstractmethod
    async def update_vectors(
        self,
        collection_name: str,
        vectors: List[List[float]],
        payloads: List[Dict],
        ids: List[str]
    ) -> bool:
        """更新向量"""
        pass
    
    @abstractmethod
    async def get_collection_info(self, collection_name: str) -> Optional[Dict]:
        """获取集合信息"""
        pass
    
    @abstractmethod
    async def health_check(self) -> bool:
        """健康检查"""
        pass


class QdrantVectorService(VectorServiceBase):
    """Qdrant向量数据库服务"""
    
    def __init__(self):
        config = VectorDBConfig.get_qdrant_config()
        self.client = QdrantClient(
            host=config["host"],
            port=config["port"],
            api_key=config.get("api_key")
        )
        
    async def create_collection(
        self, 
        collection_name: str, 
        vector_dimension: int,
        distance_metric: str = "cosine"
    ) -> bool:
        """创建Qdrant集合"""
        try:
            # 映射距离度量
            distance_map = {
                "cosine": Distance.COSINE,
                "euclidean": Distance.EUCLID,
                "dot": Distance.DOT
            }
            
            distance = distance_map.get(distance_metric, Distance.COSINE)
            
            # 检查集合是否已存在
            collections = self.client.get_collections()
            existing_names = [col.name for col in collections.collections]
            
            if collection_name in existing_names:
                logger.info(f"集合 {collection_name} 已存在")
                return True
            
            # 创建集合
            self.client.create_collection(
                collection_name=collection_name,
                vectors_config=VectorParams(
                    size=vector_dimension,
                    distance=distance
                )
            )
            
            logger.info(f"成功创建Qdrant集合: {collection_name}")
            return True
            
        except Exception as e:
            logger.error(f"创建Qdrant集合失败: {e}")
            return False
    
    async def delete_collection(self, collection_name: str) -> bool:
        """删除Qdrant集合"""
        try:
            self.client.delete_collection(collection_name)
            logger.info(f"成功删除Qdrant集合: {collection_name}")
            return True
        except Exception as e:
            logger.error(f"删除Qdrant集合失败: {e}")
            return False
    
    async def insert_vectors(
        self,
        collection_name: str,
        vectors: List[List[float]],
        payloads: List[Dict],
        ids: Optional[List[str]] = None
    ) -> List[str]:
        """插入向量到Qdrant"""
        try:
            if not ids:
                ids = [str(uuid.uuid4()) for _ in vectors]
            
            points = []
            for i, (vector, payload) in enumerate(zip(vectors, payloads)):
                point = models.PointStruct(
                    id=ids[i],
                    vector=vector,
                    payload=payload
                )
                points.append(point)
            
            operation_info = self.client.upsert(
                collection_name=collection_name,
                points=points
            )
            
            if operation_info.status == models.UpdateStatus.COMPLETED:
                logger.debug(f"成功插入 {len(vectors)} 个向量到 {collection_name}")
                return ids
            else:
                logger.error(f"插入向量失败: {operation_info}")
                return []
                
        except Exception as e:
            logger.error(f"插入向量到Qdrant失败: {e}")
            return []
    
    async def search_vectors(
        self,
        collection_name: str,
        query_vector: List[float],
        top_k: int = 5,
        score_threshold: Optional[float] = None,
        filter_conditions: Optional[Dict] = None
    ) -> List[Dict]:
        """在Qdrant中搜索向量"""
        try:
            # 构建过滤条件
            query_filter = None
            if filter_conditions:
                query_filter = models.Filter(**filter_conditions)
            
            # 执行搜索
            search_result = self.client.search(
                collection_name=collection_name,
                query_vector=query_vector,
                limit=top_k,
                score_threshold=score_threshold,
                query_filter=query_filter,
                with_payload=True,
                with_vectors=False
            )
            
            # 格式化结果
            results = []
            for point in search_result:
                result = {
                    "id": str(point.id),
                    "score": point.score,
                    "payload": point.payload or {}
                }
                results.append(result)
            
            logger.debug(f"在 {collection_name} 中搜索到 {len(results)} 个结果")
            return results
            
        except Exception as e:
            logger.error(f"Qdrant向量搜索失败: {e}")
            return []
    
    async def delete_vectors(
        self,
        collection_name: str,
        ids: List[str]
    ) -> bool:
        """从Qdrant删除向量"""
        try:
            operation_info = self.client.delete(
                collection_name=collection_name,
                points_selector=models.PointIdsList(
                    points=ids
                )
            )
            
            if operation_info.status == models.UpdateStatus.COMPLETED:
                logger.debug(f"成功从 {collection_name} 删除 {len(ids)} 个向量")
                return True
            else:
                logger.error(f"删除向量失败: {operation_info}")
                return False
                
        except Exception as e:
            logger.error(f"从Qdrant删除向量失败: {e}")
            return False
    
    async def update_vectors(
        self,
        collection_name: str,
        vectors: List[List[float]],
        payloads: List[Dict],
        ids: List[str]
    ) -> bool:
        """更新Qdrant中的向量"""
        try:
            # Qdrant的upsert操作可以用于更新
            result_ids = await self.insert_vectors(
                collection_name, vectors, payloads, ids
            )
            return len(result_ids) == len(ids)
            
        except Exception as e:
            logger.error(f"更新Qdrant向量失败: {e}")
            return False
    
    async def get_collection_info(self, collection_name: str) -> Optional[Dict]:
        """获取Qdrant集合信息"""
        try:
            collection_info = self.client.get_collection(collection_name)
            
            return {
                "name": collection_name,
                "status": collection_info.status,
                "vectors_count": collection_info.vectors_count,
                "indexed_vectors_count": collection_info.indexed_vectors_count,
                "points_count": collection_info.points_count,
                "segments_count": collection_info.segments_count,
                "config": {
                    "params": collection_info.config.params.__dict__ if collection_info.config.params else {},
                    "hnsw_config": collection_info.config.hnsw_config.__dict__ if collection_info.config.hnsw_config else {},
                    "optimizer_config": collection_info.config.optimizer_config.__dict__ if collection_info.config.optimizer_config else {},
                }
            }
            
        except Exception as e:
            logger.error(f"获取Qdrant集合信息失败: {e}")
            return None
    
    async def health_check(self) -> bool:
        """Qdrant健康检查"""
        try:
            self.client.get_collections()
            return True
        except Exception as e:
            logger.error(f"Qdrant健康检查失败: {e}")
            return False
    
    async def get_point_by_id(self, collection_name: str, point_id: str) -> Optional[Dict]:
        """根据ID获取点"""
        try:
            points = self.client.retrieve(
                collection_name=collection_name,
                ids=[point_id],
                with_payload=True,
                with_vectors=True
            )
            
            if points:
                point = points[0]
                return {
                    "id": str(point.id),
                    "vector": point.vector,
                    "payload": point.payload or {}
                }
            return None
            
        except Exception as e:
            logger.error(f"获取Qdrant点失败: {e}")
            return None
    
    async def scroll_points(
        self,
        collection_name: str,
        limit: int = 100,
        offset: Optional[str] = None,
        filter_conditions: Optional[Dict] = None
    ) -> Tuple[List[Dict], Optional[str]]:
        """分页获取点"""
        try:
            query_filter = None
            if filter_conditions:
                query_filter = models.Filter(**filter_conditions)
            
            scroll_result = self.client.scroll(
                collection_name=collection_name,
                limit=limit,
                offset=offset,
                scroll_filter=query_filter,
                with_payload=True,
                with_vectors=False
            )
            
            points = []
            for point in scroll_result[0]:
                points.append({
                    "id": str(point.id),
                    "payload": point.payload or {}
                })
            
            next_offset = scroll_result[1] if len(scroll_result) > 1 else None
            
            return points, next_offset
            
        except Exception as e:
            logger.error(f"Qdrant分页获取点失败: {e}")
            return [], None


class VectorService:
    """向量服务工厂类"""
    
    def __init__(self):
        self.db_type = settings.VECTOR_DB_TYPE.lower()
        self._service = None
    
    def get_service(self) -> VectorServiceBase:
        """获取向量服务实例"""
        if self._service is None:
            if self.db_type == "qdrant":
                self._service = QdrantVectorService()
            elif self.db_type == "milvus":
                # TODO: 实现Milvus服务
                raise NotImplementedError("Milvus服务尚未实现")
            else:
                raise ValueError(f"不支持的向量数据库类型: {self.db_type}")
        
        return self._service
    
    async def create_collection(
        self, 
        collection_name: str, 
        vector_dimension: int,
        distance_metric: str = "cosine"
    ) -> bool:
        """创建集合"""
        service = self.get_service()
        return await service.create_collection(collection_name, vector_dimension, distance_metric)
    
    async def delete_collection(self, collection_name: str) -> bool:
        """删除集合"""
        service = self.get_service()
        return await service.delete_collection(collection_name)
    
    async def insert_vectors(
        self,
        collection_name: str,
        vectors: List[List[float]],
        payloads: List[Dict],
        ids: Optional[List[str]] = None
    ) -> List[str]:
        """插入向量"""
        service = self.get_service()
        return await service.insert_vectors(collection_name, vectors, payloads, ids)
    
    async def search_vectors(
        self,
        collection_name: str,
        query_vector: List[float],
        top_k: int = 5,
        score_threshold: Optional[float] = None,
        filter_conditions: Optional[Dict] = None
    ) -> List[Dict]:
        """搜索向量"""
        service = self.get_service()
        return await service.search_vectors(
            collection_name, query_vector, top_k, score_threshold, filter_conditions
        )
    
    async def delete_vectors(self, collection_name: str, ids: List[str]) -> bool:
        """删除向量"""
        service = self.get_service()
        return await service.delete_vectors(collection_name, ids)
    
    async def update_vectors(
        self,
        collection_name: str,
        vectors: List[List[float]],
        payloads: List[Dict],
        ids: List[str]
    ) -> bool:
        """更新向量"""
        service = self.get_service()
        return await service.update_vectors(collection_name, vectors, payloads, ids)
    
    async def get_collection_info(self, collection_name: str) -> Optional[Dict]:
        """获取集合信息"""
        service = self.get_service()
        return await service.get_collection_info(collection_name)
    
    async def health_check(self) -> bool:
        """健康检查"""
        service = self.get_service()
        return await service.health_check()
