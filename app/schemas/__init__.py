"""
Pydantic数据验证模型
"""

from datetime import datetime, date
from typing import Optional, List
from pydantic import BaseModel, Field
from enum import Enum


class Gender(str, Enum):
    MALE = "male"
    FEMALE = "female"
    UNKNOWN = "unknown"


class FamilyRole(str, Enum):
    CREATOR = "creator"
    ADMIN = "admin"
    EDITOR = "editor"
    VIEWER = "viewer"


class RelationType(str, Enum):
    FATHER = "father"
    MOTHER = "mother"
    SPOUSE = "spouse"
    CHILD = "child"


# ==================== 用户 ====================

class UserBase(BaseModel):
    nickname: Optional[str] = None
    avatar: Optional[str] = None


class UserCreate(UserBase):
    pass


class UserResponse(UserBase):
    id: int
    openid: Optional[str] = None
    phone: Optional[str] = None
    is_vip: bool = False
    vip_expire_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


class UserToken(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ==================== 家族 ====================

class FamilyBase(BaseModel):
    name: str = Field(..., max_length=100)
    description: Optional[str] = None
    surname: Optional[str] = Field(None, max_length=50)
    origin: Optional[str] = Field(None, max_length=200)
    generation_rule: Optional[str] = None
    is_public: bool = False


class FamilyCreate(FamilyBase):
    pass


class FamilyUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    surname: Optional[str] = None
    origin: Optional[str] = None
    generation_rule: Optional[str] = None
    is_public: Optional[bool] = None


class FamilyResponse(FamilyBase):
    id: int
    creator_id: int
    invite_code: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class FamilyMemberBase(BaseModel):
    nickname: Optional[str] = None


class FamilyMemberCreate(FamilyMemberBase):
    family_id: int


class FamilyMemberResponse(FamilyMemberBase):
    id: int
    user_id: int
    family_id: int
    role: FamilyRole
    joined_at: datetime

    class Config:
        from_attributes = True


# ==================== 成员 ====================

class MemberBase(BaseModel):
    name: str = Field(..., max_length=100)
    gender: Gender = Gender.UNKNOWN
    birth_date: Optional[date] = None
    death_date: Optional[date] = None
    birth_place: Optional[str] = None
    generation: Optional[str] = None
    biography: Optional[str] = None
    photo_url: Optional[str] = None
    is_alive: bool = True


class MemberCreate(MemberBase):
    pass


class MemberUpdate(BaseModel):
    name: Optional[str] = None
    gender: Optional[Gender] = None
    birth_date: Optional[date] = None
    death_date: Optional[date] = None
    birth_place: Optional[str] = None
    generation: Optional[str] = None
    biography: Optional[str] = None
    photo_url: Optional[str] = None
    is_alive: Optional[bool] = None


class MemberResponse(MemberBase):
    id: int
    family_id: int
    created_at: datetime

    class Config:
        from_attributes = True


# ==================== 关系 ====================

class RelationBase(BaseModel):
    relation_type: RelationType
    is_bio: bool = True
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    note: Optional[str] = None


class RelationCreate(RelationBase):
    member_id: int
    related_member_id: int


class RelationResponse(RelationBase):
    id: int
    member_id: int
    related_member_id: int
    created_at: datetime

    class Config:
        from_attributes = True


# ==================== 树图 ====================

class TreeNode(BaseModel):
    id: int
    name: str
    gender: Gender
    generation: Optional[str] = None
    photo_url: Optional[str] = None
    birth_date: Optional[date] = None
    death_date: Optional[date] = None
    is_alive: bool = True
    relations: List[dict] = []  # [{"type": "father", "member_id": 1}, ...]
    children: List[int] = []  # 子节点ID列表


class TreeData(BaseModel):
    family_id: int
    root_nodes: List[int]  # 根节点ID列表
    nodes: dict  # {node_id: TreeNode}
    total_generations: int


# ==================== 图书 ====================

class BookBase(BaseModel):
    title: str = Field(..., max_length=200)
    author: Optional[str] = None
    description: Optional[str] = None


class BookCreate(BookBase):
    family_id: int
    file_type: str = "pdf"


class BookResponse(BookBase):
    id: int
    family_id: int
    file_type: str
    file_url: str
    total_pages: int
    cover_url: Optional[str] = None
    uploaded_by: int
    created_at: datetime

    class Config:
        from_attributes = True


class BookPageResponse(BaseModel):
    id: int
    book_id: int
    page_number: int
    image_url: str
    ocr_text: Optional[str] = None

    class Config:
        from_attributes = True


# ==================== 快照 ====================

class SnapshotBase(BaseModel):
    version_name: str = Field(..., max_length=100)
    description: Optional[str] = None


class SnapshotCreate(SnapshotBase):
    pass


class SnapshotResponse(SnapshotBase):
    id: int
    family_id: int
    created_by: int
    created_at: datetime

    class Config:
        from_attributes = True


# ==================== 支付 ====================

class PaymentCreate(BaseModel):
    product_type: str  # unlock_match, vip_month, vip_year
    match_id: Optional[int] = None  # 解锁匹配时需要


class PaymentResponse(BaseModel):
    id: int
    order_no: str
    product_type: str
    amount: int
    status: str
    paid_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True
