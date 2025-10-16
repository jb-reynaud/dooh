"""
Dooh (Digital Out-of-Home) model.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from .base import Base


class Dooh(Base):
    """DOOH (Digital Out-of-Home) model"""
    __tablename__ = 'doohs'

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    creator_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    creator = relationship("User", back_populates="doohs")
    campaigns = relationship(
        "Campaign",
        secondary="campaign_dooh",
        back_populates="doohs"
    )

    def to_dict(self, include_creator=False, include_campaigns=False):
        """Convert model to dictionary"""
        result = {
            'id': self.id,
            'name': self.name,
            'creator_id': self.creator_id,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

        if include_creator and self.creator:
            result['creator'] = self.creator.to_dict()

        if include_campaigns:
            result['campaigns'] = [
                {'id': c.id, 'asset_url': c.asset_url, 'duration': c.duration}
                for c in self.campaigns
            ]

        return result
