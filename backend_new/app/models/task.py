"""Task model for project task management."""
from datetime import datetime, timezone
from typing import Optional
from sqlalchemy import String, Integer, Text, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
import enum

from app.core.database import Base


class TaskType(str, enum.Enum):
    """Task type enumeration."""
    KOL_SCREENING = "kol_screening"  # KOL筛选任务
    CONTENT_REVIEW = "content_review"  # 内容审核任务
    PUBLISH_TRACKING = "publish_tracking"  # 发布跟踪任务
    DATA_COLLECTION = "data_collection"  # 数据收集任务
    NEGOTIATION = "negotiation"  # 商务洽谈任务
    CONTRACT_SIGNING = "contract_signing"  # 合同签署任务


class TaskStatus(str, enum.Enum):
    """Task status enumeration."""
    PENDING = "pending"  # 待处理
    IN_PROGRESS = "in_progress"  # 进行中
    COMPLETED = "completed"  # 已完成
    CANCELLED = "cancelled"  # 已取消


class TaskPriority(str, enum.Enum):
    """Task priority enumeration."""
    LOW = "low"  # 低优先级
    MEDIUM = "medium"  # 中优先级
    HIGH = "high"  # 高优先级
    URGENT = "urgent"  # 紧急


class Task(Base):
    """Task model for managing project tasks."""

    __tablename__ = "tasks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    project_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    project_kol_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("project_kol_list.id", ondelete="SET NULL"), nullable=True, index=True
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    task_type: Mapped[TaskType] = mapped_column(
        SQLEnum(TaskType, native_enum=False, length=50),
        nullable=False,
        default=TaskType.KOL_SCREENING,
        index=True
    )
    status: Mapped[TaskStatus] = mapped_column(
        SQLEnum(TaskStatus, native_enum=False, length=50),
        nullable=False,
        default=TaskStatus.PENDING,
        index=True
    )
    priority: Mapped[TaskPriority] = mapped_column(
        SQLEnum(TaskPriority, native_enum=False, length=50),
        nullable=False,
        default=TaskPriority.MEDIUM,
        index=True
    )
    assignee_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True
    )
    creator_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    due_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    progress: Mapped[int] = mapped_column(Integer, default=0, nullable=False)  # 0-100
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Relationships
    project: Mapped["Project"] = relationship("Project", back_populates="tasks")
    project_kol: Mapped[Optional["ProjectKOLList"]] = relationship(
        "ProjectKOLList", back_populates="tasks"
    )
    assignee: Mapped[Optional["User"]] = relationship(
        "User", foreign_keys=[assignee_id], back_populates="assigned_tasks"
    )
    creator: Mapped["User"] = relationship(
        "User", foreign_keys=[creator_id], back_populates="created_tasks"
    )

    def __repr__(self) -> str:
        return f"<Task {self.id}: {self.title} ({self.status.value})>"
