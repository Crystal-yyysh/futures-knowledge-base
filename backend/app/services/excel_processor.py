"""
Excel处理服务
"""
import hashlib
import json
from typing import Optional
from pathlib import Path
import openpyxl
from openpyxl import load_workbook
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from uuid import UUID

from app.core.config import get_settings
from app.models import Document, KnowledgeChunk, IndexingTask
from app.services.embedding import encode_texts


settings = get_settings()


class ExcelProcessor:
    """Excel处理器"""
    
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.workbook: Optional[openpyxl.Workbook] = None
    
    def load(self) -> None:
        """加载Excel文件"""
        self.workbook = load_workbook(self.file_path, data_only=True)
    
    def get_sheets(self) -> list[str]:
        """获取所有Sheet名称"""
        if not self.workbook:
            self.load()
        return self.workbook.sheetnames
    
    def get_sheet_data(self, sheet_name: str) -> list[list[str]]:
        """获取Sheet数据"""
        if not self.workbook:
            self.load()
        
        sheet = self.workbook[sheet_name]
        data = []
        
        for row in sheet.iter_rows(values_only=True):
            data.append([str(cell) if cell is not None else "" for cell in row])
        
        return data
    
    def process_sheet(
        self,
        sheet_name: str,
        document_id: UUID,
    ) -> list[dict]:
        """处理Sheet并生成知识块"""
        if not self.workbook:
            self.load()
        
        data = self.get_sheet_data(sheet_name)
        if not data or len(data) < 2:
            return []
        
        # 第一行作为表头
        headers = data[0]
        chunks = []
        
        # 从第二行开始处理
        for row_idx, row in enumerate(data[1:], start=2):
            if not any(row):  # 跳过空行
                continue
            
            for col_idx, cell_value in enumerate(row):
                if col_idx >= len(headers):
                    break
                
                col_name = headers[col_idx]
                if not col_name or not cell_value:
                    continue
                
                # 构建内容
                content = f"{sheet_name} - {col_name}: {cell_value}"
                
                chunk = {
                    "document_id": document_id,
                    "sheet_name": sheet_name,
                    "row_num": row_idx,
                    "col_name": col_name,
                    "cell_value": str(cell_value),
                    "content": content,
                }
                chunks.append(chunk)
        
        return chunks
    
    def process_all(
        self,
        document_id: UUID,
        db: AsyncSession,
    ) -> int:
        """处理整个Excel文件"""
        if not self.workbook:
            self.load()
        
        sheets = self.get_sheets()
        total_chunks = 0
        
        # 更新文档状态
        await db.execute(
            update(Document)
            .where(Document.id == document_id)
            .values(
                sheet_count=len(sheets),
                status="processing",
            )
        )
        await db.commit()
        
        # 创建索引任务
        task = IndexingTask(
            document_id=document_id,
            status="processing",
            total_chunks=0,
        )
        db.add(task)
        await db.commit()
        
        try:
            all_chunks = []
            for sheet_name in sheets:
                chunks = self.process_sheet(sheet_name, document_id)
                all_chunks.extend(chunks)
            
            # 批量生成embedding
            if all_chunks:
                texts = [c["content"] for c in all_chunks]
                embeddings = encode_texts(texts)
                
                # 保存知识块
                for i, chunk_data in enumerate(all_chunks):
                    chunk = KnowledgeChunk(
                        document_id=chunk_data["document_id"],
                        sheet_name=chunk_data["sheet_name"],
                        row_num=chunk_data["row_num"],
                        col_name=chunk_data["col_name"],
                        cell_value=chunk_data["cell_value"],
                        content=chunk_data["content"],
                        content_vector=embeddings[i].tolist(),
                        keywords=self._extract_keywords(chunk_data["content"]),
                    )
                    db.add(chunk)
                
                total_chunks = len(all_chunks)
            
            # 更新文档和任务状态
            from datetime import datetime
            await db.execute(
                update(Document)
                .where(Document.id == document_id)
                .values(
                    status="completed",
                    processed_at=datetime.utcnow(),
                )
            )
            await db.execute(
                update(IndexingTask)
                .where(IndexingTask.id == task.id)
                .values(
                    status="completed",
                    total_chunks=total_chunks,
                    processed_chunks=total_chunks,
                    completed_at=datetime.utcnow(),
                )
            )
            await db.commit()
        
        except Exception as e:
            await db.execute(
                update(Document)
                .where(Document.id == document_id)
                .values(status="failed")
            )
            await db.execute(
                update(IndexingTask)
                .where(IndexingTask.id == task.id)
                .values(
                    status="failed",
                    error_message=str(e),
                )
            )
            await db.commit()
            raise
        
        return total_chunks
    
    def _extract_keywords(self, text: str) -> list[str]:
        """提取关键词"""
        # 简单分词
        words = text.lower().replace(":", " ").replace("-", " ").split()
        # 去重并过滤
        keywords = list(set(w for w in words if len(w) > 1))
        return keywords[:10]


def calculate_file_hash(file_path: str) -> str:
    """计算文件哈希"""
    sha256 = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            sha256.update(chunk)
    return sha256.hexdigest()


async def process_document(
    document_id: UUID,
    file_path: str,
    db: AsyncSession,
) -> int:
    """处理文档"""
    processor = ExcelProcessor(file_path)
    return await processor.process_all(document_id, db)