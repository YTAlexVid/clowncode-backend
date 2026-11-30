from sqlalchemy import JSON, Column, DateTime, ForeignKey, Index, Integer, String, Text, func
from database import Base
from models.task_search import task_search_vector


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(100), nullable=False)
    description = Column(Text, nullable=False)
    difficulty = Column(String(20))  # Easy / Medium / Hard
    topic = Column(String(30))  # Arrays / Strings / Stack / Trees / DP
    examples = Column(JSON)  # [{input, output, explanation}]
    constraints = Column(JSON)  # ["2 ≤ nums.length ≤ 10⁴", ...]
    starter_code = Column(JSON)  # {python, javascript, java, cpp}
    test_cases = Column(JSON, nullable=False, default=list)
    created_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"))


    created_at = Column(DateTime(timezone=True), default=func.now(), server_default=func.now())


TASK_SEARCH_INDEX = Index(
    "ix_tasks_full_text", task_search_vector(Task), postgresql_using="gin"
).ddl_if(dialect="postgresql")
Task.__table__.append_constraint(TASK_SEARCH_INDEX)
