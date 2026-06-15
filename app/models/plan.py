import uuid
from sqlalchemy import Column, String, Integer, Text, Numeric, ForeignKey, Date, Time
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from app.core.database import Base
from app.models.base import TimestampMixin

class PlanParticipant(Base, TimestampMixin):
    __tablename__ = "plan_participants"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    plan_id = Column(UUID(as_uuid=True), ForeignKey("plans.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    status = Column(String(20), default="PENDING", nullable=False)  # PENDING, APPROVED, REJECTED, CANCELLED

    # Relationships
    plan = relationship("Plan", back_populates="participant_associations")
    user = relationship("User", lazy="selectin")

    def __repr__(self) -> str:
        return f"<PlanParticipant(plan_id={self.plan_id}, user_id={self.user_id}, status={self.status})>"

class Plan(Base, TimestampMixin):
    __tablename__ = "plans"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    creator_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    activity_type = Column(String(100), nullable=False)
    
    date = Column(Date, nullable=False)
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)
    
    budget = Column(Numeric(10, 2), nullable=False)
    skill_level = Column(String(20), nullable=False)  # BEGINNER, INTERMEDIATE, ADVANCED
    max_participants = Column(Integer, nullable=False)
    approval_mode = Column(String(20), default="AUTO", nullable=False)  # AUTO, MANUAL
    status = Column(String(20), default="ACTIVE", nullable=False)  # DRAFT, ACTIVE, COMPLETED, ARCHIVED
    
    # Location
    latitude = Column(Numeric(10, 6), nullable=False)
    longitude = Column(Numeric(10, 6), nullable=False)
    city = Column(String(100), nullable=False)
    
    joining_rate = Column(Numeric(5, 2), default=0.00, nullable=True)

    # Relationships
    creator = relationship("User", back_populates="created_plans", lazy="selectin")
    participant_associations = relationship(
        "PlanParticipant",
        back_populates="plan",
        cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Plan(title={self.title}, creator_id={self.creator_id}, status={self.status})>"
