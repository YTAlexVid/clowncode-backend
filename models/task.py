from sqlalchemy import Column, ForeignKey, Integer, String, Text
from database import Base


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(100), nullable=False)
    description = Column(Text, nullable=False)
    difficulty = Column(String(20))  # Easy / Medium / Hard
    created_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"))
