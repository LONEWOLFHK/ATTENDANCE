"""Database models using SQLAlchemy ORM."""

from datetime import datetime, date
from sqlalchemy import (
    create_engine, Column, Integer, String, Date, DateTime,
    ForeignKey, UniqueConstraint, CheckConstraint, Index
)
from sqlalchemy.orm import relationship, declarative_base

Base = declarative_base()

class Student(Base):
    """Student model."""
    __tablename__ = 'students'

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    roll_number = Column(String(50), unique=True, nullable=False)
    class_name = Column(String(50), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationship
    attendance_records = relationship('Attendance', back_populates='student')

    def __repr__(self):
        return f"<Student(name='{self.name}', roll='{self.roll_number}', class='{self.class_name}')>"

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'roll_number': self.roll_number,
            'class': self.class_name,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class Attendance(Base):
    """Attendance record model."""
    __tablename__ = 'attendance'

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey('students.id'), nullable=False)
    date = Column(Date, nullable=False)
    status = Column(String(20), nullable=False)
    marked_by = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    student = relationship('Student', back_populates='attendance_records')

    # Constraints
    __table_args__ = (
        UniqueConstraint('student_id', 'date', name='unique_student_date'),
        CheckConstraint("status IN ('PRESENT', 'ABSENT', 'LATE', 'LEAVE')", name='check_status'),
        Index('idx_attendance_date', 'date'),
        Index('idx_attendance_student', 'student_id'),
    )

    def __repr__(self):
        return f"<Attendance(student_id={self.student_id}, date={self.date}, status='{self.status}')>"

    def to_dict(self):
        return {
            'id': self.id,
            'student_id': self.student_id,
            'date': self.date.isoformat() if self.date else None,
            'status': self.status,
            'marked_by': self.marked_by,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }