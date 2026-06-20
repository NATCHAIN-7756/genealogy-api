"""
家谱管理系统数据库模型
"""

from datetime import datetime, date
from typing import Optional, List
from enum import Enum
from sqlalchemy import String, Text, DateTime, Date, Integer, Boolean, ForeignKey, Enum as SQLEnum, LargeBinary
from sqlalchemy.orm import Mapped, mapped_column, relationship, DeclarativeBase
from sqlalchemy.sql import func


class Base(DeclarativeBase):
    pass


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
    ADOPTED_CHILD = "adopted_child"
    ADOPTIVE_PARENT = "adoptive_parent"


# ==================== 用户系统 ====================

class User(Base):
    """系统用户"""
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    openid: Mapped[Optional[str]] = mapped_column(String(100), unique=True, index=True)
    nickname: Mapped[Optional[str]] = mapped_column(String(100))
    avatar: Mapped[Optional[str]] = mapped_column(String(500))
    phone: Mapped[Optional[str]] = mapped_column(String(20), unique=True)
    is_active: Mapped[bool] = mapped_column(default=True)
    is_vip: Mapped[bool] = mapped_column(default=False)
    vip_expire_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), onupdate=func.now())

    # 关系
    families: Mapped[List["FamilyMember"]] = relationship(back_populates="user")
    payments: Mapped[List["Payment"]] = relationship(back_populates="user")


# ==================== 家族系统 ====================

class Family(Base):
    """家族"""
    __tablename__ = "families"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    description: Mapped[Optional[str]] = mapped_column(Text)
    creator_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    surname: Mapped[Optional[str]] = mapped_column(String(50))  # 姓氏
    origin: Mapped[Optional[str]] = mapped_column(String(200))  # 祖籍
    generation_rule: Mapped[Optional[str]] = mapped_column(String(500))  # 辈分规则
    is_public: Mapped[bool] = mapped_column(default=False)
    invite_code: Mapped[Optional[str]] = mapped_column(String(50), unique=True, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), onupdate=func.now())

    # 关系
    members: Mapped[List["FamilyMember"]] = relationship(back_populates="family")
    person_records: Mapped[List["Member"]] = relationship(back_populates="family")
    snapshots: Mapped[List["FamilySnapshot"]] = relationship(back_populates="family")
    books: Mapped[List["Book"]] = relationship(back_populates="family")


class FamilyMember(Base):
    """用户-家族关联（家族成员权限）"""
    __tablename__ = "family_members"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    family_id: Mapped[int] = mapped_column(ForeignKey("families.id"))
    role: Mapped[FamilyRole] = mapped_column(SQLEnum(FamilyRole), default=FamilyRole.VIEWER)
    nickname: Mapped[Optional[str]] = mapped_column(String(100))  # 在家族中的称呼
    joined_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())

    # 关系
    user: Mapped["User"] = relationship(back_populates="families")
    family: Mapped["Family"] = relationship(back_populates="members")


# ==================== 成员系统 ====================

class Member(Base):
    """家族成员档案（家谱中的人物）"""
    __tablename__ = "members"

    id: Mapped[int] = mapped_column(primary_key=True)
    family_id: Mapped[int] = mapped_column(ForeignKey("families.id"))
    name: Mapped[str] = mapped_column(String(100))
    gender: Mapped[Gender] = mapped_column(SQLEnum(Gender), default=Gender.UNKNOWN)
    birth_date: Mapped[Optional[date]] = mapped_column(Date)
    death_date: Mapped[Optional[date]] = mapped_column(Date)
    birth_place: Mapped[Optional[str]] = mapped_column(String(200))
    generation: Mapped[Optional[str]] = mapped_column(String(50))  # 辈分
    biography: Mapped[Optional[str]] = mapped_column(Text)  # 生平简介
    photo_url: Mapped[Optional[str]] = mapped_column(String(500))
    is_alive: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), onupdate=func.now())

    # 关系
    family: Mapped["Family"] = relationship(back_populates="person_records")
    relations_from: Mapped[List["Relation"]] = relationship(
        "Relation", foreign_keys="Relation.member_id", back_populates="member"
    )
    relations_to: Mapped[List["Relation"]] = relationship(
        "Relation", foreign_keys="Relation.related_member_id", back_populates="related_member"
    )


class Relation(Base):
    """成员关系"""
    __tablename__ = "relations"

    id: Mapped[int] = mapped_column(primary_key=True)
    member_id: Mapped[int] = mapped_column(ForeignKey("members.id"))
    related_member_id: Mapped[int] = mapped_column(ForeignKey("members.id"))
    relation_type: Mapped[RelationType] = mapped_column(SQLEnum(RelationType))
    is_bio: Mapped[bool] = mapped_column(default=True)  # 是否血缘关系
    start_date: Mapped[Optional[date]] = mapped_column(Date)  # 关系开始时间（如结婚日期）
    end_date: Mapped[Optional[date]] = mapped_column(Date)  # 关系结束时间（如离婚日期）
    note: Mapped[Optional[str]] = mapped_column(String(500))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())

    # 关系
    member: Mapped["Member"] = relationship(foreign_keys=[member_id], back_populates="relations_from")
    related_member: Mapped["Member"] = relationship(foreign_keys=[related_member_id], back_populates="relations_to")


# ==================== 匹配系统 ====================

class MatchRecord(Base):
    """匹配记录"""
    __tablename__ = "match_records"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    member_id: Mapped[int] = mapped_column(ForeignKey("members.id"))
    matched_member_id: Mapped[int] = mapped_column(ForeignKey("members.id"))
    score: Mapped[float] = mapped_column(Integer)  # 匹配得分 0-100
    is_unlocked: Mapped[bool] = mapped_column(default=False)
    unlocked_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())


# ==================== 支付系统 ====================

class Payment(Base):
    """支付记录"""
    __tablename__ = "payments"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    order_no: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    product_type: Mapped[str] = mapped_column(String(50))  # unlock_match, vip_month, vip_year
    amount: Mapped[int] = mapped_column(Integer)  # 单位：分
    status: Mapped[str] = mapped_column(String(20), default="pending")  # pending, paid, failed, refunded
    transaction_id: Mapped[Optional[str]] = mapped_column(String(100))
    paid_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())

    # 关系
    user: Mapped["User"] = relationship(back_populates="payments")


# ==================== 图书系统 ====================

class Book(Base):
    """家谱图书"""
    __tablename__ = "books"

    id: Mapped[int] = mapped_column(primary_key=True)
    family_id: Mapped[int] = mapped_column(ForeignKey("families.id"))
    title: Mapped[str] = mapped_column(String(200))
    author: Mapped[Optional[str]] = mapped_column(String(100))
    description: Mapped[Optional[str]] = mapped_column(Text)
    file_type: Mapped[str] = mapped_column(String(20))  # pdf, image
    file_url: Mapped[str] = mapped_column(String(500))
    total_pages: Mapped[int] = mapped_column(default=0)
    cover_url: Mapped[Optional[str]] = mapped_column(String(500))
    uploaded_by: Mapped[int] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())

    # 关系
    family: Mapped["Family"] = relationship(back_populates="books")
    pages: Mapped[List["BookPage"]] = relationship(back_populates="book")


class BookPage(Base):
    """图书页面"""
    __tablename__ = "book_pages"

    id: Mapped[int] = mapped_column(primary_key=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id"))
    page_number: Mapped[int] = mapped_column(Integer)
    image_url: Mapped[str] = mapped_column(String(500))
    ocr_text: Mapped[Optional[str]] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())

    # 关系
    book: Mapped["Book"] = relationship(back_populates="pages")
    annotations: Mapped[List["BookAnnotation"]] = relationship(back_populates="page")


class BookAnnotation(Base):
    """页面标注"""
    __tablename__ = "book_annotations"

    id: Mapped[int] = mapped_column(primary_key=True)
    page_id: Mapped[int] = mapped_column(ForeignKey("book_pages.id"))
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    x: Mapped[float] = mapped_column(Integer)  # 坐标百分比
    y: Mapped[float] = mapped_column(Integer)
    width: Mapped[float] = mapped_column(Integer)
    height: Mapped[float] = mapped_column(Integer)
    content: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())

    # 关系
    page: Mapped["BookPage"] = relationship(back_populates="annotations")


# ==================== 历史版本 ====================

class FamilySnapshot(Base):
    """家谱快照（历史版本）"""
    __tablename__ = "family_snapshots"

    id: Mapped[int] = mapped_column(primary_key=True)
    family_id: Mapped[int] = mapped_column(ForeignKey("families.id"))
    version_name: Mapped[str] = mapped_column(String(100))
    description: Mapped[Optional[str]] = mapped_column(Text)
    snapshot_data: Mapped[str] = mapped_column(Text)  # JSON格式的完整家谱数据
    created_by: Mapped[int] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())

    # 关系
    family: Mapped["Family"] = relationship(back_populates="snapshots")
