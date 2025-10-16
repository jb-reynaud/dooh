"""
Campaign model.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Table
from sqlalchemy.orm import relationship
from .base import Base


# Association table for many-to-many relationship between Campaign and Dooh
campaign_dooh_association = Table(
    'campaign_dooh',
    Base.metadata,
    Column('campaign_id', Integer, ForeignKey('campaigns.id', ondelete='CASCADE'), primary_key=True),
    Column('dooh_id', Integer, ForeignKey('doohs.id', ondelete='CASCADE'), primary_key=True),
    Column('order', Integer, nullable=False, default=0),  # Display order for this campaign on this DOOH
    Column('created_at', DateTime, default=datetime.utcnow, nullable=False)
)


class Campaign(Base):
    """Campaign model"""
    __tablename__ = 'campaigns'

    id = Column(Integer, primary_key=True, index=True)
    asset_url = Column(String(500), nullable=False)
    duration = Column(Integer, nullable=True)  # Duration in seconds
    creator_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    creator = relationship("User", back_populates="campaigns")
    doohs = relationship(
        "Dooh",
        secondary=campaign_dooh_association,
        back_populates="campaigns"
    )

    def to_dict(self, include_creator=False, include_doohs=False):
        """Convert model to dictionary"""
        result = {
            'id': self.id,
            'asset_url': self.asset_url,
            'duration': self.duration,
            'creator_id': self.creator_id,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

        if include_creator and self.creator:
            result['creator'] = self.creator.to_dict()

        if include_doohs:
            result['doohs'] = [
                {'id': d.id, 'name': d.name}
                for d in self.doohs
            ]

        return result
