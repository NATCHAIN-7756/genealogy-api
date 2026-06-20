"""
成员管理路由 - 家族成员档案和关系管理
"""

from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models import Member, Family, FamilyMember, Relation, RelationType
from app.schemas import MemberCreate, MemberUpdate, MemberResponse, RelationCreate, RelationResponse

router = APIRouter()


@router.post("", response_model=MemberResponse, summary="添加家族成员", description="在家谱中添加一个新成员")
async def create_member(
    data: MemberCreate,
    db: AsyncSession = Depends(get_db)
):
    """添加家族成员
    
    - **name**: 姓名（必填）
    - **gender**: 性别（male/female/unknown）
    - **birth_date**: 出生日期
    - **death_date**: 去世日期
    - **birth_place**: 出生地
    - **generation**: 辈分
    - **biography**: 生平简介
    - **is_alive**: 是否在世
    """
    result = await db.execute(
        select(Family).where(Family.id == data.family_id)
    )
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="家族不存在")
    
    member = Member(**data.model_dump())
    db.add(member)
    await db.commit()
    await db.refresh(member)
    return member


@router.get("/family/{family_id}", response_model=List[MemberResponse], summary="获取成员列表", description="获取指定家族的所有成员列表")
async def list_members(
    family_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取家族成员列表，按辈分和ID排序"""
    result = await db.execute(
        select(Member).where(Member.family_id == family_id).order_by(Member.generation, Member.id)
    )
    return result.scalars().all()


@router.get("/{member_id}", response_model=MemberResponse, summary="获取成员详情", description="获取指定成员的详细信息")
async def get_member(
    member_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取成员详情"""
    result = await db.execute(
        select(Member).where(Member.id == member_id)
    )
    member = result.scalar_one_or_none()
    
    if not member:
        raise HTTPException(status_code=404, detail="成员不存在")
    
    return member


@router.put("/{member_id}", response_model=MemberResponse, summary="更新成员信息", description="更新成员的基本信息")
async def update_member(
    member_id: int,
    data: MemberUpdate,
    db: AsyncSession = Depends(get_db)
):
    """更新成员信息"""
    result = await db.execute(
        select(Member).where(Member.id == member_id)
    )
    member = result.scalar_one_or_none()
    
    if not member:
        raise HTTPException(status_code=404, detail="成员不存在")
    
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(member, key, value)
    
    await db.commit()
    await db.refresh(member)
    return member


@router.delete("/{member_id}", summary="删除成员", description="删除指定成员及其所有关系")
async def delete_member(
    member_id: int,
    db: AsyncSession = Depends(get_db)
):
    """删除成员（同时删除相关关系）"""
    result = await db.execute(
        select(Member).where(Member.id == member_id)
    )
    member = result.scalar_one_or_none()
    
    if not member:
        raise HTTPException(status_code=404, detail="成员不存在")
    
    await db.delete(member)
    await db.commit()
    return {"message": "删除成功"}


# ==================== 关系管理 ====================

@router.post("/relations", response_model=RelationResponse, summary="添加成员关系", description="建立两个成员之间的关系")
async def create_relation(
    data: RelationCreate,
    db: AsyncSession = Depends(get_db)
):
    """添加成员关系
    
    - **member_id**: 成员ID
    - **related_member_id**: 关联成员ID
    - **relation_type**: 关系类型（father/mother/spouse/child）
    - **is_bio**: 是否血缘关系
    """
    result = await db.execute(select(Member).where(Member.id == data.member_id))
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="成员不存在")
    
    result = await db.execute(select(Member).where(Member.id == data.related_member_id))
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="关联成员不存在")
    
    relation = Relation(**data.model_dump())
    db.add(relation)
    await db.commit()
    await db.refresh(relation)
    return relation


@router.get("/{member_id}/relations", response_model=List[RelationResponse], summary="获取成员关系", description="获取指定成员的所有关系")
async def get_relations(
    member_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取成员的所有关系（包括作为主体和客体的关系）"""
    result = await db.execute(
        select(Relation).where(
            (Relation.member_id == member_id) | (Relation.related_member_id == member_id)
        )
    )
    return result.scalars().all()
