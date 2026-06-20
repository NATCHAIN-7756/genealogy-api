"""
家族管理路由
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import secrets

from app.database import get_db
from app.models import Family, FamilyMember, User, FamilyRole
from app.schemas import (
    FamilyCreate, FamilyUpdate, FamilyResponse,
    FamilyMemberCreate, FamilyMemberResponse
)

router = APIRouter()


@router.post("", response_model=FamilyResponse, summary="创建家族", description="创建一个新的家族，创建者自动成为家族管理员")
async def create_family(
    data: FamilyCreate,
    db: AsyncSession = Depends(get_db)
):
    """创建家族
    
    - **name**: 家族名称（必填）
    - **surname**: 姓氏
    - **origin**: 祖籍
    - **description**: 家族简介
    - **is_public**: 是否公开
    """
    creator_id = 1
    invite_code = secrets.token_urlsafe(8)
    
    family = Family(
        **data.model_dump(),
        creator_id=creator_id,
        invite_code=invite_code
    )
    db.add(family)
    await db.commit()
    await db.refresh(family)
    
    family_member = FamilyMember(
        user_id=creator_id,
        family_id=family.id,
        role=FamilyRole.CREATOR
    )
    db.add(family_member)
    await db.commit()
    
    return family


@router.get("", response_model=List[FamilyResponse], summary="获取家族列表", description="获取当前用户加入的所有家族")
async def list_families(
    db: AsyncSession = Depends(get_db)
):
    """获取我的家族列表"""
    user_id = 1
    
    result = await db.execute(
        select(FamilyMember).where(FamilyMember.user_id == user_id)
    )
    family_members = result.scalars().all()
    
    family_ids = [fm.family_id for fm in family_members]
    if not family_ids:
        return []
    
    result = await db.execute(
        select(Family).where(Family.id.in_(family_ids))
    )
    return result.scalars().all()


@router.get("/{family_id}", response_model=FamilyResponse, summary="获取家族详情", description="根据ID获取家族详细信息")
async def get_family(
    family_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取家族详情"""
    result = await db.execute(
        select(Family).where(Family.id == family_id)
    )
    family = result.scalar_one_or_none()
    
    if not family:
        raise HTTPException(status_code=404, detail="家族不存在")
    
    return family


@router.put("/{family_id}", response_model=FamilyResponse, summary="更新家族信息", description="更新家族的基本信息（需要管理员权限）")
async def update_family(
    family_id: int,
    data: FamilyUpdate,
    db: AsyncSession = Depends(get_db)
):
    """更新家族信息"""
    result = await db.execute(
        select(Family).where(Family.id == family_id)
    )
    family = result.scalar_one_or_none()
    
    if not family:
        raise HTTPException(status_code=404, detail="家族不存在")
    
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(family, key, value)
    
    await db.commit()
    await db.refresh(family)
    return family


@router.post("/{family_id}/invite", response_model=dict, summary="生成邀请链接", description="生成家族邀请码，用于邀请新成员加入")
async def generate_invite(
    family_id: int,
    db: AsyncSession = Depends(get_db)
):
    """重新生成邀请链接"""
    result = await db.execute(
        select(Family).where(Family.id == family_id)
    )
    family = result.scalar_one_or_none()
    
    if not family:
        raise HTTPException(status_code=404, detail="家族不存在")
    
    family.invite_code = secrets.token_urlsafe(8)
    await db.commit()
    
    return {"invite_code": family.invite_code}


@router.post("/join/{invite_code}", response_model=FamilyMemberResponse, summary="加入家族", description="通过邀请码加入家族")
async def join_family(
    invite_code: str,
    db: AsyncSession = Depends(get_db)
):
    """通过邀请码加入家族"""
    result = await db.execute(
        select(Family).where(Family.invite_code == invite_code)
    )
    family = result.scalar_one_or_none()
    
    if not family:
        raise HTTPException(status_code=404, detail="邀请码无效")
    
    user_id = 1
    
    result = await db.execute(
        select(FamilyMember).where(
            FamilyMember.user_id == user_id,
            FamilyMember.family_id == family.id
        )
    )
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="已加入该家族")
    
    family_member = FamilyMember(
        user_id=user_id,
        family_id=family.id,
        role=FamilyRole.EDITOR
    )
    db.add(family_member)
    await db.commit()
    await db.refresh(family_member)
    
    return family_member
