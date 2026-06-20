"""
成员管理路由
"""

from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models import Member, Family, FamilyMember, Relation, RelationType
from app.schemas import MemberCreate, MemberUpdate, MemberResponse, RelationCreate, RelationResponse

router = APIRouter()


@router.post("", response_model=MemberResponse)
async def create_member(
    data: MemberCreate,
    db: AsyncSession = Depends(get_db)
):
    """添加家族成员"""
    # 检查家族是否存在
    result = await db.execute(
        select(Family).where(Family.id == data.family_id)
    )
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="家族不存在")
    
    # TODO: 检查用户权限
    
    member = Member(**data.model_dump())
    db.add(member)
    await db.commit()
    await db.refresh(member)
    return member


@router.get("/family/{family_id}", response_model=List[MemberResponse])
async def list_members(
    family_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取家族成员列表"""
    result = await db.execute(
        select(Member).where(Member.family_id == family_id).order_by(Member.generation, Member.id)
    )
    return result.scalars().all()


@router.get("/{member_id}", response_model=MemberResponse)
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


@router.put("/{member_id}", response_model=MemberResponse)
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


@router.delete("/{member_id}")
async def delete_member(
    member_id: int,
    db: AsyncSession = Depends(get_db)
):
    """删除成员"""
    result = await db.execute(
        select(Member).where(Member.id == member_id)
    )
    member = result.scalar_one_or_none()
    
    if not member:
        raise HTTPException(status_code=404, detail="成员不存在")
    
    # 删除相关关系
    await db.execute(
        select(Relation).where(
            (Relation.member_id == member_id) | (Relation.related_member_id == member_id)
        )
    )
    # TODO: 删除关系
    
    await db.delete(member)
    await db.commit()
    return {"message": "删除成功"}


# ==================== 关系管理 ====================

@router.post("/relations", response_model=RelationResponse)
async def create_relation(
    data: RelationCreate,
    db: AsyncSession = Depends(get_db)
):
    """添加成员关系"""
    # 检查成员是否存在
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


@router.get("/{member_id}/relations", response_model=List[RelationResponse])
async def get_relations(
    member_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取成员的所有关系"""
    result = await db.execute(
        select(Relation).where(
            (Relation.member_id == member_id) | (Relation.related_member_id == member_id)
        )
    )
    return result.scalars().all()
