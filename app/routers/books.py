"""
图书阅读器路由 - 家谱图书上传和管理
"""

import os
import uuid
import shutil
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query, Form
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models import Book, BookPage, BookAnnotation, Family
from app.schemas import BookCreate, BookResponse, BookPageResponse
from app.config import settings

router = APIRouter()


@router.post("", response_model=BookResponse, summary="上传家谱图书", description="上传家谱相关的PDF或图片文件")
async def upload_book(
    family_id: int = Form(...),
    title: str = Form(...),
    file: UploadFile = File(...),
    author: Optional[str] = Form(None),
    description: Optional[str] = Form(None),
    db: AsyncSession = Depends(get_db)
):
    """上传家谱图书，支持格式：PDF、EPUB、JPG、PNG"""
    result = await db.execute(select(Family).where(Family.id == family_id))
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="家族不存在")
    
    file_type = file.filename.split(".")[-1].lower()
    if file_type not in ["pdf", "epub", "jpg", "jpeg", "png"]:
        raise HTTPException(status_code=400, detail="仅支持PDF、EPUB和图片格式")
    
    # 生成唯一文件名
    unique_name = f"{uuid.uuid4().hex}.{file_type}"
    book_dir = os.path.join(settings.BOOK_DIR, str(family_id))
    os.makedirs(book_dir, exist_ok=True)
    
    file_path = os.path.join(book_dir, unique_name)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # 存储可访问的URL路径
    file_url = f"/books/{family_id}/{unique_name}"
    
    book = Book(
        family_id=family_id,
        title=title,
        author=author,
        description=description,
        file_type=file_type,
        file_url=file_url,
        uploaded_by=1
    )
    db.add(book)
    await db.commit()
    await db.refresh(book)
    
    return book


@router.get("", response_model=List[BookResponse], summary="获取图书列表", description="获取所有或指定家族的图书列表")
async def list_books(
    family_id: Optional[int] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """获取图书列表"""
    query = select(Book)
    if family_id:
        query = query.where(Book.family_id == family_id)
    query = query.order_by(Book.created_at.desc())
    
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/{book_id}", response_model=BookResponse, summary="获取图书详情", description="获取指定图书的详细信息")
async def get_book(
    book_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取图书详情"""
    result = await db.execute(select(Book).where(Book.id == book_id))
    book = result.scalar_one_or_none()
    
    if not book:
        raise HTTPException(status_code=404, detail="图书不存在")
    
    return book


@router.get("/{book_id}/pages", response_model=List[BookPageResponse], summary="获取图书页面", description="获取图书的所有页面列表")
async def get_pages(
    book_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取图书页面列表"""
    result = await db.execute(
        select(BookPage).where(BookPage.book_id == book_id).order_by(BookPage.page_number)
    )
    return result.scalars().all()


@router.delete("/{book_id}", summary="删除图书", description="删除指定图书及其文件")
async def delete_book(
    book_id: int,
    db: AsyncSession = Depends(get_db)
):
    """删除图书"""
    result = await db.execute(select(Book).where(Book.id == book_id))
    book = result.scalar_one_or_none()
    
    if not book:
        raise HTTPException(status_code=404, detail="图书不存在")
    
    # 删除文件
    if book.file_url:
        file_path = os.path.join(settings.BOOK_DIR, book.file_url.replace("/books/", ""))
        if os.path.exists(file_path):
            os.remove(file_path)
    
    await db.delete(book)
    await db.commit()
    
    return {"message": "删除成功"}
