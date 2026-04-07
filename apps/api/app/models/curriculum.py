from sqlalchemy import JSON, Boolean, Column, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import relationship

from app.db.session import Base


class CurriculumVersion(Base):
    __tablename__ = 'curriculum_versions'

    id = Column(Integer, primary_key=True, index=True)
    version = Column(String(50), nullable=False, unique=True, index=True)
    checksum = Column(String(64), nullable=False)
    payload_json = Column(JSON, nullable=False)
    is_active = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    activated_at = Column(DateTime(timezone=True), nullable=True)

    logs = relationship('CurriculumImportLog', back_populates='version', cascade='all, delete-orphan')


class CurriculumImportLog(Base):
    __tablename__ = 'curriculum_import_logs'

    id = Column(Integer, primary_key=True, index=True)
    version_id = Column(Integer, ForeignKey('curriculum_versions.id', ondelete='SET NULL'), nullable=True, index=True)
    action = Column(String(30), nullable=False, index=True)
    status = Column(String(20), nullable=False)
    actor = Column(String(255), nullable=True)
    message = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    version = relationship('CurriculumVersion', back_populates='logs')
