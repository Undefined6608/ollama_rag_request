"""
文档处理服务
"""
import asyncio
import hashlib
import json
import os
import uuid
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from pathlib import Path

import aiofiles
import pandas as pd
from docx import Document as DocxDocument
from loguru import logger
from PyPDF2 import PdfReader

from backend.core.config import settings
from backend.models.document import Document, DocumentStatus
from backend.services.embedding_service import EmbeddingService
from backend.services.vector_service import VectorService


class DocumentProcessor:
    """文档处理器基类"""
    
    def __init__(self):
        self.chunk_size = settings.CHUNK_SIZE
        self.chunk_overlap = settings.CHUNK_OVERLAP
        
    async def extract_text(self, file_path: str, file_type: str) -> str:
        """提取文档文本"""
        try:
            if file_type.lower() == "pdf":
                return await self._extract_pdf_text(file_path)
            elif file_type.lower() in ["docx", "doc"]:
                return await self._extract_docx_text(file_path)
            elif file_type.lower() == "txt":
                return await self._extract_txt_text(file_path)
            elif file_type.lower() == "md":
                return await self._extract_markdown_text(file_path)
            elif file_type.lower() == "html":
                return await self._extract_html_text(file_path)
            elif file_type.lower() == "csv":
                return await self._extract_csv_text(file_path)
            elif file_type.lower() == "json":
                return await self._extract_json_text(file_path)
            else:
                raise ValueError(f"不支持的文件类型: {file_type}")
                
        except Exception as e:
            logger.error(f"提取文档文本失败: {e}")
            raise
    
    async def _extract_pdf_text(self, file_path: str) -> str:
        """提取PDF文本"""
        try:
            text_parts = []
            
            # 在线程池中运行PDF读取
            def read_pdf():
                with open(file_path, 'rb') as file:
                    pdf_reader = PdfReader(file)
                    for page in pdf_reader.pages:
                        text = page.extract_text()
                        if text.strip():
                            text_parts.append(text.strip())
                return "\n\n".join(text_parts)
            
            loop = asyncio.get_event_loop()
            text = await loop.run_in_executor(None, read_pdf)
            
            return text
            
        except Exception as e:
            logger.error(f"提取PDF文本失败: {e}")
            return ""
    
    async def _extract_docx_text(self, file_path: str) -> str:
        """提取DOCX文本"""
        try:
            def read_docx():
                doc = DocxDocument(file_path)
                text_parts = []
                
                for paragraph in doc.paragraphs:
                    text = paragraph.text.strip()
                    if text:
                        text_parts.append(text)
                
                return "\n\n".join(text_parts)
            
            loop = asyncio.get_event_loop()
            text = await loop.run_in_executor(None, read_docx)
            
            return text
            
        except Exception as e:
            logger.error(f"提取DOCX文本失败: {e}")
            return ""
    
    async def _extract_txt_text(self, file_path: str) -> str:
        """提取TXT文本"""
        try:
            async with aiofiles.open(file_path, 'r', encoding='utf-8') as file:
                text = await file.read()
            return text.strip()
            
        except UnicodeDecodeError:
            # 尝试其他编码
            for encoding in ['gbk', 'gb2312', 'latin1']:
                try:
                    async with aiofiles.open(file_path, 'r', encoding=encoding) as file:
                        text = await file.read()
                    return text.strip()
                except:
                    continue
            
            logger.error(f"无法解码文本文件: {file_path}")
            return ""
            
        except Exception as e:
            logger.error(f"提取TXT文本失败: {e}")
            return ""
    
    async def _extract_markdown_text(self, file_path: str) -> str:
        """提取Markdown文本"""
        try:
            async with aiofiles.open(file_path, 'r', encoding='utf-8') as file:
                content = await file.read()
            
            # 简单的Markdown清理（移除格式标记）
            import re
            
            # 移除代码块
            content = re.sub(r'```[\s\S]*?```', '', content)
            # 移除内联代码
            content = re.sub(r'`[^`]*`', '', content)
            # 移除链接
            content = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', content)
            # 移除图片
            content = re.sub(r'!\[([^\]]*)\]\([^\)]+\)', '', content)
            # 移除标题标记
            content = re.sub(r'^#{1,6}\s+', '', content, flags=re.MULTILINE)
            # 移除加粗和斜体
            content = re.sub(r'\*\*([^\*]+)\*\*', r'\1', content)
            content = re.sub(r'\*([^\*]+)\*', r'\1', content)
            
            return content.strip()
            
        except Exception as e:
            logger.error(f"提取Markdown文本失败: {e}")
            return ""
    
    async def _extract_html_text(self, file_path: str) -> str:
        """提取HTML文本"""
        try:
            async with aiofiles.open(file_path, 'r', encoding='utf-8') as file:
                content = await file.read()
            
            # 简单的HTML清理
            import re
            
            # 移除script和style标签
            content = re.sub(r'<script[\s\S]*?</script>', '', content, flags=re.IGNORECASE)
            content = re.sub(r'<style[\s\S]*?</style>', '', content, flags=re.IGNORECASE)
            # 移除HTML标签
            content = re.sub(r'<[^>]+>', '', content)
            # 解码HTML实体
            import html
            content = html.unescape(content)
            
            return content.strip()
            
        except Exception as e:
            logger.error(f"提取HTML文本失败: {e}")
            return ""
    
    async def _extract_csv_text(self, file_path: str) -> str:
        """提取CSV文本"""
        try:
            def read_csv():
                df = pd.read_csv(file_path)
                
                # 将CSV转换为文本描述
                text_parts = []
                text_parts.append(f"CSV文件包含 {len(df)} 行数据，列包括: {', '.join(df.columns.tolist())}")
                
                # 添加前几行数据作为示例
                if len(df) > 0:
                    text_parts.append("\n数据示例:")
                    for i, row in df.head(5).iterrows():
                        row_text = ", ".join([f"{col}: {val}" for col, val in row.items() if pd.notna(val)])
                        text_parts.append(f"第{i+1}行: {row_text}")
                
                return "\n".join(text_parts)
            
            loop = asyncio.get_event_loop()
            text = await loop.run_in_executor(None, read_csv)
            
            return text
            
        except Exception as e:
            logger.error(f"提取CSV文本失败: {e}")
            return ""
    
    async def _extract_json_text(self, file_path: str) -> str:
        """提取JSON文本"""
        try:
            async with aiofiles.open(file_path, 'r', encoding='utf-8') as file:
                content = await file.read()
            
            # 解析JSON并转换为可读文本
            data = json.loads(content)
            
            def json_to_text(obj, prefix=""):
                if isinstance(obj, dict):
                    parts = []
                    for key, value in obj.items():
                        if isinstance(value, (dict, list)):
                            parts.append(f"{prefix}{key}: {json_to_text(value, prefix + '  ')}")
                        else:
                            parts.append(f"{prefix}{key}: {value}")
                    return "\n".join(parts)
                elif isinstance(obj, list):
                    parts = []
                    for i, item in enumerate(obj[:10]):  # 限制列表长度
                        if isinstance(item, (dict, list)):
                            parts.append(f"{prefix}[{i}]: {json_to_text(item, prefix + '  ')}")
                        else:
                            parts.append(f"{prefix}[{i}]: {item}")
                    if len(obj) > 10:
                        parts.append(f"{prefix}... 还有 {len(obj) - 10} 个项目")
                    return "\n".join(parts)
                else:
                    return str(obj)
            
            return json_to_text(data)
            
        except Exception as e:
            logger.error(f"提取JSON文本失败: {e}")
            return ""
    
    def split_text_into_chunks(
        self, 
        text: str, 
        chunk_size: Optional[int] = None,
        chunk_overlap: Optional[int] = None
    ) -> List[Dict]:
        """将文本分割成块"""
        chunk_size = chunk_size or self.chunk_size
        chunk_overlap = chunk_overlap or self.chunk_overlap
        
        if not text.strip():
            return []
        
        # 按段落分割
        paragraphs = text.split('\n\n')
        chunks = []
        current_chunk = ""
        chunk_index = 0
        
        for paragraph in paragraphs:
            paragraph = paragraph.strip()
            if not paragraph:
                continue
            
            # 如果当前块加上新段落超过限制，保存当前块
            if len(current_chunk) + len(paragraph) > chunk_size and current_chunk:
                chunk_id = str(uuid.uuid4())
                chunks.append({
                    "id": chunk_id,
                    "content": current_chunk.strip(),
                    "chunk_index": chunk_index,
                    "word_count": len(current_chunk.strip().split()),
                    "char_count": len(current_chunk.strip())
                })
                
                # 处理重叠
                if chunk_overlap > 0:
                    overlap_text = current_chunk[-chunk_overlap:]
                    current_chunk = overlap_text + "\n\n" + paragraph
                else:
                    current_chunk = paragraph
                
                chunk_index += 1
            else:
                if current_chunk:
                    current_chunk += "\n\n" + paragraph
                else:
                    current_chunk = paragraph
        
        # 保存最后一个块
        if current_chunk.strip():
            chunk_id = str(uuid.uuid4())
            chunks.append({
                "id": chunk_id,
                "content": current_chunk.strip(),
                "chunk_index": chunk_index,
                "word_count": len(current_chunk.strip().split()),
                "char_count": len(current_chunk.strip())
            })
        
        return chunks


class DocumentService:
    """文档服务类"""
    
    def __init__(self):
        self.processor = DocumentProcessor()
        self.embedding_service = EmbeddingService()
        self.vector_service = VectorService()
        self.upload_dir = Path(settings.UPLOAD_DIR)
        self.upload_dir.mkdir(parents=True, exist_ok=True)
    
    async def save_uploaded_file(
        self, 
        file_content: bytes, 
        filename: str,
        knowledge_base_id: int
    ) -> Tuple[str, str]:
        """保存上传的文件"""
        try:
            # 生成文件哈希作为唯一标识
            file_hash = hashlib.md5(file_content).hexdigest()
            file_ext = Path(filename).suffix
            new_filename = f"{file_hash}{file_ext}"
            
            # 创建知识库目录
            kb_dir = self.upload_dir / str(knowledge_base_id)
            kb_dir.mkdir(exist_ok=True)
            
            file_path = kb_dir / new_filename
            
            # 保存文件
            async with aiofiles.open(file_path, 'wb') as f:
                await f.write(file_content)
            
            logger.info(f"文件保存成功: {file_path}")
            return str(file_path), new_filename
            
        except Exception as e:
            logger.error(f"保存文件失败: {e}")
            raise Exception(f"文件保存失败: {e}")
    
    async def process_document(
        self, 
        document: Document,
        chunk_size: Optional[int] = None,
        chunk_overlap: Optional[int] = None,
        embedding_model: Optional[str] = None
    ) -> bool:
        """处理文档"""
        try:
            logger.info(f"开始处理文档: {document.filename}")
            
            # 更新状态为处理中
            document.status = DocumentStatus.PROCESSING
            
            # 提取文本
            text = await self.processor.extract_text(
                document.file_path, 
                document.file_type
            )
            
            if not text.strip():
                document.status = DocumentStatus.FAILED
                document.processing_error = "无法提取文档文本"
                return False
            
            # 统计信息
            document.word_count = len(text.split())
            
            # 分割文本
            chunks = self.processor.split_text_into_chunks(
                text, chunk_size, chunk_overlap
            )
            
            if not chunks:
                document.status = DocumentStatus.FAILED
                document.processing_error = "文档分块失败"
                return False
            
            document.chunk_count = len(chunks)
            
            # 向量化处理
            success = await self._vectorize_chunks(
                document, chunks, embedding_model
            )
            
            if success:
                document.status = DocumentStatus.COMPLETED
                document.is_vectorized = True
                document.processed_at = datetime.utcnow()
                logger.info(f"文档处理完成: {document.filename}")
            else:
                document.status = DocumentStatus.FAILED
                document.processing_error = "向量化处理失败"
            
            return success
            
        except Exception as e:
            logger.error(f"处理文档失败: {e}")
            document.status = DocumentStatus.FAILED
            document.processing_error = str(e)
            return False
    
    async def _vectorize_chunks(
        self, 
        document: Document, 
        chunks: List[Dict],
        embedding_model: Optional[str] = None
    ) -> bool:
        """向量化文档块"""
        try:
            # 获取知识库的向量集合名称
            collection_name = f"kb_{document.knowledge_base_id}"
            
            # 确保向量集合存在
            embedding_dim = await self.embedding_service.get_embedding_dimension()
            await self.vector_service.create_collection(
                collection_name, embedding_dim
            )
            
            # 准备文本列表
            texts = [chunk["content"] for chunk in chunks]
            
            # 生成嵌入向量
            embeddings = await self.embedding_service.encode_texts(texts)
            
            if len(embeddings) != len(chunks):
                logger.error("嵌入向量数量与文档块数量不匹配")
                return False
            
            # 准备向量数据
            vector_ids = []
            payloads = []
            
            for chunk, embedding in zip(chunks, embeddings):
                vector_id = chunk["id"]
                vector_ids.append(vector_id)
                
                payload = {
                    "document_id": document.id,
                    "document_name": document.filename,
                    "chunk_index": chunk["chunk_index"],
                    "content": chunk["content"],
                    "word_count": chunk["word_count"],
                    "char_count": chunk["char_count"],
                    "knowledge_base_id": document.knowledge_base_id,
                    "created_at": datetime.utcnow().isoformat()
                }
                payloads.append(payload)
            
            # 插入向量数据库
            inserted_ids = await self.vector_service.insert_vectors(
                collection_name, embeddings, payloads, vector_ids
            )
            
            if len(inserted_ids) == len(chunks):
                # 保存向量ID到文档记录
                document.vector_ids = json.dumps(vector_ids)
                document.embedding_model = embedding_model or settings.EMBEDDING_MODEL
                logger.info(f"成功向量化 {len(chunks)} 个文档块")
                return True
            else:
                logger.error("部分文档块向量化失败")
                return False
                
        except Exception as e:
            logger.error(f"向量化文档块失败: {e}")
            return False
    
    async def delete_document_vectors(self, document: Document) -> bool:
        """删除文档的向量数据"""
        try:
            if not document.vector_ids:
                return True
            
            collection_name = f"kb_{document.knowledge_base_id}"
            vector_ids = json.loads(document.vector_ids)
            
            success = await self.vector_service.delete_vectors(
                collection_name, vector_ids
            )
            
            if success:
                logger.info(f"成功删除文档 {document.filename} 的向量数据")
            
            return success
            
        except Exception as e:
            logger.error(f"删除文档向量失败: {e}")
            return False
    
    async def reprocess_document(
        self, 
        document: Document,
        new_chunk_size: Optional[int] = None,
        new_chunk_overlap: Optional[int] = None,
        new_embedding_model: Optional[str] = None
    ) -> bool:
        """重新处理文档"""
        try:
            # 删除原有向量数据
            if document.is_vectorized:
                await self.delete_document_vectors(document)
            
            # 重置文档状态
            document.status = DocumentStatus.PENDING
            document.is_vectorized = False
            document.vector_ids = None
            document.processing_error = None
            
            # 重新处理
            return await self.process_document(
                document, new_chunk_size, new_chunk_overlap, new_embedding_model
            )
            
        except Exception as e:
            logger.error(f"重新处理文档失败: {e}")
            return False
    
    def get_supported_file_types(self) -> List[str]:
        """获取支持的文件类型"""
        return settings.ALLOWED_EXTENSIONS
    
    def validate_file_type(self, filename: str) -> bool:
        """验证文件类型"""
        file_ext = Path(filename).suffix.lower().lstrip('.')
        return file_ext in self.get_supported_file_types()
    
    def validate_file_size(self, file_size: int) -> bool:
        """验证文件大小"""
        max_size = settings.get_max_file_size_bytes()
        return file_size <= max_size
    
    async def get_document_chunks(
        self, 
        document: Document
    ) -> List[Dict]:
        """获取文档的所有块"""
        try:
            if not document.is_vectorized or not document.vector_ids:
                return []
            
            collection_name = f"kb_{document.knowledge_base_id}"
            vector_ids = json.loads(document.vector_ids)
            
            chunks = []
            for vector_id in vector_ids:
                if hasattr(self.vector_service.get_service(), 'get_point_by_id'):
                    point = await self.vector_service.get_service().get_point_by_id(
                        collection_name, vector_id
                    )
                    if point:
                        chunks.append({
                            "id": point["id"],
                            "content": point["payload"].get("content", ""),
                            "chunk_index": point["payload"].get("chunk_index", 0),
                            "word_count": point["payload"].get("word_count", 0),
                            "char_count": point["payload"].get("char_count", 0)
                        })
            
            # 按chunk_index排序
            chunks.sort(key=lambda x: x["chunk_index"])
            return chunks
            
        except Exception as e:
            logger.error(f"获取文档块失败: {e}")
            return []
