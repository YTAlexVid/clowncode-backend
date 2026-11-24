from sqlalchemy import JSON, Column, ForeignKey, Integer, String, Text
from database import Base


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
