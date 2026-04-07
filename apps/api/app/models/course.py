from sqlalchemy import JSON, Column, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint, func
from sqlalchemy.orm import relationship

from app.db.session import Base


class Course(Base):
    __tablename__ = 'courses'

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(100), unique=True, nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    modules = relationship('Module', back_populates='course', cascade='all, delete-orphan')


class Module(Base):
    __tablename__ = 'modules'
    __table_args__ = (UniqueConstraint('course_id', 'slug', name='uq_module_course_slug'),)

    id = Column(Integer, primary_key=True, index=True)
    course_id = Column(Integer, ForeignKey('courses.id', ondelete='CASCADE'), nullable=False, index=True)
    slug = Column(String(100), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    order_index = Column(Integer, nullable=False, default=0)

    course = relationship('Course', back_populates='modules')
    lessons = relationship('Lesson', back_populates='module', cascade='all, delete-orphan')


class Lesson(Base):
    __tablename__ = 'lessons'
    __table_args__ = (UniqueConstraint('module_id', 'slug', name='uq_lesson_module_slug'),)

    id = Column(Integer, primary_key=True, index=True)
    module_id = Column(Integer, ForeignKey('modules.id', ondelete='CASCADE'), nullable=False, index=True)
    slug = Column(String(120), nullable=False)
    title = Column(String(200), nullable=False)
    content_md = Column(Text, nullable=False)
    explanation = Column(Text, nullable=False, default='')
    code_examples = Column(JSON, nullable=False, default=list)
    exercises = Column(JSON, nullable=False, default=list)
    expected_output = Column(Text, nullable=False, default='')
    lesson_type = Column(String(50), nullable=False, default='tutorial')
    order_index = Column(Integer, nullable=False, default=0)

    module = relationship('Module', back_populates='lessons')
