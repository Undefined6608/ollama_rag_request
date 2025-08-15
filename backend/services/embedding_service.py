"""
嵌入模型服务
"""
import os
import time
from typing import List, Optional, Union

import numpy as np
from loguru import logger
from sentence_transformers import SentenceTransformer

from backend.core.config import settings


class EmbeddingService:
    """嵌入模型服务类"""
    
    def __init__(self):
        self.model_name = settings.EMBEDDING_MODEL
        self.device = settings.EMBEDDING_DEVICE
        self.batch_size = settings.EMBEDDING_BATCH_SIZE
        self.max_seq_length = settings.MAX_SEQ_LENGTH
        self._model = None
        
    async def _load_model(self) -> SentenceTransformer:
        """加载嵌入模型"""
        if self._model is None:
            try:
                logger.info(f"正在加载嵌入模型: {self.model_name}")
                
                # 检查模型是否已下载
                cache_dir = os.path.expanduser("~/.cache/huggingface/transformers")
                model_path = os.path.join(cache_dir, self.model_name.replace("/", "--"))
                
                if not os.path.exists(model_path):
                    logger.info(f"首次使用模型 {self.model_name}，正在下载...")
                
                self._model = SentenceTransformer(
                    self.model_name,
                    device=self.device
                )
                
                # 设置最大序列长度
                if hasattr(self._model, 'max_seq_length'):
                    self._model.max_seq_length = self.max_seq_length
                
                logger.info(f"嵌入模型加载成功: {self.model_name}")
                
            except Exception as e:
                logger.error(f"加载嵌入模型失败: {e}")
                raise Exception(f"无法加载嵌入模型 {self.model_name}: {e}")
        
        return self._model
    
    async def encode_texts(
        self, 
        texts: Union[str, List[str]], 
        batch_size: Optional[int] = None,
        normalize_embeddings: bool = True
    ) -> List[List[float]]:
        """
        对文本进行向量化编码
        
        Args:
            texts: 待编码的文本或文本列表
            batch_size: 批处理大小
            normalize_embeddings: 是否归一化向量
            
        Returns:
            向量列表
        """
        if isinstance(texts, str):
            texts = [texts]
        
        if not texts:
            return []
        
        try:
            model = await self._load_model()
            batch_size = batch_size or self.batch_size
            
            logger.debug(f"开始编码 {len(texts)} 个文本")
            start_time = time.time()
            
            # 预处理文本
            processed_texts = self._preprocess_texts(texts)
            
            # 分批编码
            all_embeddings = []
            for i in range(0, len(processed_texts), batch_size):
                batch_texts = processed_texts[i:i + batch_size]
                
                # 编码当前批次
                batch_embeddings = model.encode(
                    batch_texts,
                    normalize_embeddings=normalize_embeddings,
                    convert_to_tensor=False,
                    show_progress_bar=False
                )
                
                # 转换为列表格式
                if isinstance(batch_embeddings, np.ndarray):
                    batch_embeddings = batch_embeddings.tolist()
                
                all_embeddings.extend(batch_embeddings)
            
            encoding_time = time.time() - start_time
            logger.debug(f"编码完成，耗时: {encoding_time:.2f}秒")
            
            return all_embeddings
            
        except Exception as e:
            logger.error(f"文本编码失败: {e}")
            raise Exception(f"向量化编码失败: {e}")
    
    async def encode_single_text(self, text: str) -> List[float]:
        """编码单个文本"""
        embeddings = await self.encode_texts([text])
        return embeddings[0] if embeddings else []
    
    def _preprocess_texts(self, texts: List[str]) -> List[str]:
        """预处理文本"""
        processed = []
        
        for text in texts:
            # 去除多余空白
            text = " ".join(text.split())
            
            # 截断过长文本
            if len(text) > self.max_seq_length * 4:  # 粗略估计token数
                text = text[:self.max_seq_length * 4]
            
            processed.append(text)
        
        return processed
    
    async def get_embedding_dimension(self) -> int:
        """获取嵌入向量维度"""
        try:
            model = await self._load_model()
            
            # 测试编码获取维度
            test_embedding = model.encode(["测试文本"], convert_to_tensor=False)
            if isinstance(test_embedding, np.ndarray):
                return test_embedding.shape[1]
            else:
                return len(test_embedding[0])
                
        except Exception as e:
            logger.error(f"获取嵌入维度失败: {e}")
            # 根据常见模型返回默认维度
            if "bge-large" in self.model_name:
                return 1024
            elif "bge-base" in self.model_name:
                return 768
            elif "text2vec" in self.model_name:
                return 1024
            elif "m3e" in self.model_name:
                return 768
            else:
                return 768  # 默认维度
    
    async def compute_similarity(
        self, 
        embeddings1: List[List[float]], 
        embeddings2: List[List[float]]
    ) -> List[List[float]]:
        """
        计算嵌入向量之间的相似度
        
        Args:
            embeddings1: 第一组向量
            embeddings2: 第二组向量
            
        Returns:
            相似度矩阵
        """
        try:
            emb1 = np.array(embeddings1)
            emb2 = np.array(embeddings2)
            
            # 归一化向量
            emb1_norm = emb1 / np.linalg.norm(emb1, axis=1, keepdims=True)
            emb2_norm = emb2 / np.linalg.norm(emb2, axis=1, keepdims=True)
            
            # 计算余弦相似度
            similarity_matrix = np.dot(emb1_norm, emb2_norm.T)
            
            return similarity_matrix.tolist()
            
        except Exception as e:
            logger.error(f"计算相似度失败: {e}")
            return []
    
    async def find_most_similar(
        self, 
        query_embedding: List[float], 
        candidate_embeddings: List[List[float]],
        top_k: int = 5
    ) -> List[tuple]:
        """
        找到最相似的向量
        
        Args:
            query_embedding: 查询向量
            candidate_embeddings: 候选向量列表
            top_k: 返回前k个最相似的
            
        Returns:
            (索引, 相似度分数) 的列表
        """
        try:
            similarities = await self.compute_similarity(
                [query_embedding], 
                candidate_embeddings
            )
            
            if not similarities:
                return []
            
            # 获取相似度分数
            scores = similarities[0]
            
            # 排序并获取top_k
            indexed_scores = [(i, score) for i, score in enumerate(scores)]
            indexed_scores.sort(key=lambda x: x[1], reverse=True)
            
            return indexed_scores[:top_k]
            
        except Exception as e:
            logger.error(f"查找相似向量失败: {e}")
            return []
    
    async def validate_embedding(self, embedding: List[float]) -> bool:
        """验证嵌入向量是否有效"""
        try:
            if not embedding:
                return False
            
            expected_dim = await self.get_embedding_dimension()
            if len(embedding) != expected_dim:
                return False
            
            # 检查是否包含NaN或无穷值
            arr = np.array(embedding)
            if np.isnan(arr).any() or np.isinf(arr).any():
                return False
            
            # 检查是否为零向量
            if np.allclose(arr, 0):
                return False
            
            return True
            
        except Exception:
            return False
    
    async def health_check(self) -> bool:
        """健康检查"""
        try:
            # 尝试编码测试文本
            test_embedding = await self.encode_single_text("健康检查测试")
            return await self.validate_embedding(test_embedding)
        except Exception:
            return False
    
    def get_model_info(self) -> dict:
        """获取模型信息"""
        return {
            "model_name": self.model_name,
            "device": self.device,
            "batch_size": self.batch_size,
            "max_seq_length": self.max_seq_length,
            "is_loaded": self._model is not None
        }
