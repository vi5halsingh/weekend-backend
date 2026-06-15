import uuid
from sqlalchemy import Column, String, Integer, Text, Numeric, ForeignKey, Table
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from app.core.database import Base
from app.models.base import TimestampMixin

# Join table for User Interests (Many-to-Many)
user_interests = Table(
    "user_interests",
    Base.metadata,
    Column("user_id", UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
    Column("interest_id", UUID(as_uuid=True), ForeignKey("interests.id", ondelete="CASCADE"), primary_key=True)
)

class Interest(Base):
    __tablename__ = "interests"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), unique=True, nullable=False, index=True)

    def __repr__(self) -> str:
        return f"<Interest(name={self.name})>"

class User(Base, TimestampMixin):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    full_name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=True)  # Nullable for Google login
    google_id = Column(String(255), nullable=True, unique=True)
    auth_provider = Column(String(20), default="EMAIL", nullable=False)  # EMAIL, GOOGLE
    
    gender = Column(String(20), nullable=False)  # MALE, FEMALE, OTHER
    age = Column(Integer, nullable=False)
    profession = Column(String(100), nullable=False)
    company = Column(String(100), nullable=True)
    college = Column(String(100), nullable=True)
    bio = Column(Text, nullable=True)
    profile_photo = Column(Text, nullable=True)
    
    # Contact information (marked private, should not be exposed globally)
    phone_number = Column(String(20), nullable=True)
    whatsapp_number = Column(String(20), nullable=True)
    
    # Location coordinates
    city = Column(String(100), nullable=False)
    state = Column(String(100), nullable=False)
    country = Column(String(100), nullable=False)
    latitude = Column(Numeric(10, 6), nullable=False)
    longitude = Column(Numeric(10, 6), nullable=False)
    
    # Ratings
    rating = Column(Numeric(3, 2), default=5.00, nullable=False)

    # Relationships
    interests = relationship("Interest", secondary=user_interests, backref="users", lazy="selectin")
    created_plans = relationship("Plan", back_populates="creator", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<User(email={self.email}, full_name={self.full_name})>"
