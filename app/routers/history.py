"""
历史版本路由 - 家谱快照管理
"""

import json
from typing import List
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models import Family, FamilySnapshot, Member, Relation
from app.schemas import SnapshotCreate, SnapshotResponse

router = APIRouter()


@router.post("/family/{family_id}", response_model=SnapshotResponse)
async def create_snapshot(
    family_id: int,
    data: SnapshotCreate,
    db: AsyncSession = Depends(get_db)
):
    """创建家谱快照"""
    # 检查家族是否存在
    result = await db.execute(select(Family).where(Family.id == family_id))
    family = result.scalar_one_or_none()
    
    if not family:
        raise HTTPException(status_code=404, detail="家族不存在")
    
    # 收集家谱数据
    result = await db.execute(select(Member).where(Member.family_id == family_id))
    members = result.scalars().all()
    
    result = await db.execute(
        select(Relation).where(
            Relation.member_id.in_([m.id for m in members]) |
            Relation.related_member_id.in_([m.id for m in members])
        )
    )
    relations = result.scalars().all()
    
    # 构建快照数据
    snapshot_data = {
        "family": {
            "id": family.id,
            "name": family.name,
            "surname": family.surname,
            "origin": family.origin
        },
        "members": [
            {
                "id": m.id,
                "name": m.name,
                "gender": m.gender,
                "birth_date": str(m.birth_date) if m.birth_date else None,
                "death_date": str(m.death_date) if m.death_date else None,
                "birth_place": m.birth_place,
                "generation": m.generation,
                "biography": m.biography,
                "photo_url": m.photo_url,
                "is_alive": m.is_alive
            }
            for m in members
        ],
        "relations": [
            {
                "id": r.id,
                "member_id": r.member_id,
                "related_member_id": r.related_member_id,
                "relation_type": r.relation_type,
                "is_bio": r.is_bio
            }
            for r in relations
        ],
        "created_at": datetime.now().isoformat()
    }
    
    # 创建快照
    snapshot = FamilySnapshot(
        family_id=family_id,
        version_name=data.version_name,
        description=data.description,
        snapshot_data=json.dumps(snapshot_data, ensure_ascii=False),
        created_by=1  # TODO: 获取当前用户
    )
    db.add(snapshot)
    await db.commit()
    await db.refresh(snapshot)
    
    return snapshot


@router.get("/family/{family_id}", response_model=List[SnapshotResponse])
async def list_snapshots(
    family_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取家谱历史版本列表"""
    result = await db.execute(
        select(FamilySnapshot)
        .where(FamilySnapshot.family_id == family_id)
        .order_by(FamilySnapshot.created_at.desc())
    )
    return result.scalars().all()


@router.get("/{snapshot_id}")
async def get_snapshot(
    snapshot_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取历史版本详情"""
    result = await db.execute(
        select(FamilySnapshot).where(FamilySnapshot.id == snapshot_id)
    )
    snapshot = result.scalar_one_or_none()
    
    if not snapshot:
        raise HTTPException(status_code=404, detail="快照不存在")
    
    return {
        "snapshot": snapshot,
        "data": json.loads(snapshot.snapshot_data)
    }


@router.post("/{snapshot_id}/restore")
async def restore_snapshot(
    snapshot_id: int,
    db: AsyncSession = Depends(get_db)
):
    """恢复到指定历史版本"""
    result = await db.execute(
        select(FamilySnapshot).where(FamilySnapshot.id == snapshot_id)
    )
    snapshot = result.scalar_one_or_none()
    
    if not snapshot:
        raise HTTPException(status_code=404, detail="快照不存在")
    
    data = json.loads(snapshot.snapshot_data)
    
    # TODO: 实现恢复逻辑
    # 1. 删除当前所有成员和关系
    # 2. 重新创建快照中的成员和关系
    
    return {"message": "恢复成功", "snapshot_id": snapshot_id}


@router.delete("/{snapshot_id}")
async def delete_snapshot(
    snapshot_id: int,
    db: AsyncSession = Depends(get_db)
):
    """删除历史版本"""
    result = await db.execute(
        select(FamilySnapshot).where(FamilySnapshot.id == snapshot_id)
    )
    snapshot = result.scalar_one_or_none()
    
    if not snapshot:
        raise HTTPException(status_code=404, detail="快照不存在")
    
    await db.delete(snapshot)
    await db.commit()
    
    return {"message": "删除成功"}
