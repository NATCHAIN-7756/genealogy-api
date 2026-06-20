"""
画布树图路由 - 无限代家谱树可视化
"""

from typing import Dict, List, Optional, Set
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from collections import defaultdict

from app.database import get_db
from app.models import Family, Member, Relation, RelationType, Gender
from app.schemas import TreeData, TreeNode

router = APIRouter()


async def build_tree(
    db: AsyncSession,
    family_id: int,
    root_member_id: Optional[int] = None,
    max_depth: int = 100
) -> TreeData:
    """
    构建家族树数据结构
    
    Args:
        db: 数据库会话
        family_id: 家族ID
        root_member_id: 根节点成员ID（不指定则自动查找）
        max_depth: 最大递归深度（防止无限循环）
    """
    
    # 获取所有成员
    result = await db.execute(
        select(Member).where(Member.family_id == family_id)
    )
    members = result.scalars().all()
    member_dict = {m.id: m for m in members}
    
    # 获取所有关系
    result = await db.execute(
        select(Relation).where(
            Relation.member_id.in_(member_dict.keys()) |
            Relation.related_member_id.in_(member_dict.keys())
        )
    )
    relations = result.scalars().all()
    
    # 构建关系图
    # children_map: member_id -> [child_id]
    # parents_map: member_id -> [parent_id]
    # spouses_map: member_id -> [spouse_id]
    children_map = defaultdict(list)
    parents_map = defaultdict(list)
    spouses_map = defaultdict(list)
    
    for rel in relations:
        if rel.relation_type == RelationType.CHILD:
            # member_id 是 related_member_id 的子女
            children_map[rel.member_id].append(rel.related_member_id)
            parents_map[rel.related_member_id].append(rel.member_id)
        elif rel.relation_type == RelationType.FATHER or rel.relation_type == RelationType.MOTHER:
            # member_id 是 related_member_id 的父/母亲
            parents_map[rel.related_member_id].append(rel.member_id)
            children_map[rel.member_id].append(rel.related_member_id)
        elif rel.relation_type == RelationType.SPOUSE:
            spouses_map[rel.member_id].append(rel.related_member_id)
            spouses_map[rel.related_member_id].append(rel.member_id)
    
    # 找根节点（没有父母的成员）
    if root_member_id and root_member_id in member_dict:
        root_ids = [root_member_id]
    else:
        root_ids = [m.id for m in members if not parents_map.get(m.id)]
        if not root_ids:
            root_ids = [members[0].id] if members else []
    
    # 构建节点数据
    nodes = {}
    
    def build_node(member_id: int, depth: int = 0, visited: Set[int] = None):
        """递归构建节点"""
        if visited is None:
            visited = set()
        if member_id in visited or depth > max_depth:
            return
        visited.add(member_id)
        
        member = member_dict.get(member_id)
        if not member:
            return
        
        # 构建关系列表
        rel_list = []
        for pid in parents_map.get(member_id, []):
            rel_list.append({"type": "parent", "member_id": pid})
        for cid in children_map.get(member_id, []):
            rel_list.append({"type": "child", "member_id": cid})
        for sid in spouses_map.get(member_id, []):
            rel_list.append({"type": "spouse", "member_id": sid})
        
        nodes[member_id] = TreeNode(
            id=member.id,
            name=member.name,
            gender=member.gender,
            generation=member.generation,
            photo_url=member.photo_url,
            birth_date=member.birth_date,
            death_date=member.death_date,
            is_alive=member.is_alive,
            relations=rel_list,
            children=children_map.get(member_id, [])
        )
        
        # 递归构建子节点
        for child_id in children_map.get(member_id, []):
            build_node(child_id, depth + 1, visited)
    
    # 从根节点开始构建
    for root_id in root_ids:
        build_node(root_id)
    
    # 计算总代数
    max_gen = max(
        (m.generation for m in members if m.generation),
        default=0
    )
    
    return TreeData(
        family_id=family_id,
        root_nodes=root_ids,
        nodes={k: v.model_dump() for k, v in nodes.items()},
        total_generations=max_gen
    )


@router.get("/{family_id}", response_model=TreeData)
async def get_tree(
    family_id: int,
    root_member_id: Optional[int] = None,
    db: AsyncSession = Depends(get_db)
):
    """获取家族树数据"""
    result = await db.execute(
        select(Family).where(Family.id == family_id)
    )
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="家族不存在")
    
    return await build_tree(db, family_id, root_member_id)


@router.get("/{family_id}/node/{member_id}")
async def get_node_detail(
    family_id: int,
    member_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取节点详情及展开子节点"""
    result = await db.execute(
        select(Member).where(
            Member.id == member_id,
            Member.family_id == family_id
        )
    )
    member = result.scalar_one_or_none()
    
    if not member:
        raise HTTPException(status_code=404, detail="成员不存在")
    
    # 获取该节点的子节点
    result = await db.execute(
        select(Relation).where(
            Relation.member_id == member_id,
            Relation.relation_type == RelationType.CHILD
        )
    )
    child_relations = result.scalars().all()
    
    children = []
    for rel in child_relations:
        child_member = await db.execute(
            select(Member).where(Member.id == rel.related_member_id)
        )
        child = child_member.scalar_one_or_none()
        if child:
            children.append({
                "id": child.id,
                "name": child.name,
                "gender": child.gender,
                "generation": child.generation
            })
    
    return {
        "member": member,
        "children": children
    }


@router.get("/{family_id}/export")
async def export_tree(
    family_id: int,
    format: str = "json",
    db: AsyncSession = Depends(get_db)
):
    """导出家族树"""
    tree_data = await build_tree(db, family_id)
    
    if format == "json":
        return tree_data.model_dump()
    else:
        # TODO: 导出PDF/PNG/SVG
        raise HTTPException(status_code=400, detail="暂不支持该格式")
