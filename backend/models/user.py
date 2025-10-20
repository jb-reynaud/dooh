"""
User model.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Enum
from sqlalchemy.orm import relationship
from .base import Base
import enum


class UserRole(enum.Enum):
    """User role enumeration"""
    USER = "user"
    ADMIN = "admin"


class User(Base):
    """User model"""
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, index=True)
    pseudo = Column(String(100), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(Enum(UserRole), default=UserRole.USER, nullable=False)
    last_connexion_date = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    campaigns = relationship("Campaign", back_populates="creator", cascade="all, delete-orphan")
    doohs = relationship("Dooh", back_populates="creator", cascade="all, delete-orphan")

    def to_dict(self):
        """Convert model to dictionary"""
        return {
            'id': self.id,
            'pseudo': self.pseudo,
            'email': self.email,
            'role': self.role.value,
            'last_connexion_date': self.last_connexion_date.isoformat() if self.last_connexion_date else None,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
