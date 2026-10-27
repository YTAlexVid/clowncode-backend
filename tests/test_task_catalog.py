"""Тесты каталога задач: условия в стиле LeetCode, шаблоны кода, обновление seed и миграция колонок."""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import sessionmaker

import scripts.seed_tasks as seed_module
from database import Base, get_db
from main import app
from models.task import Task
from scripts.task_catalog import CATALOG, starter_code
from services.judge import PlaceholderJudge

engine = create_engine("sqlite:///./test_catalog.db", connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
LANGUAGES = ["python", "javascript", "java", "cpp"]


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(autouse=True)
def setup_db(monkeypatch):
    previous = app.dependency_overrides.get(get_db)
    app.dependency_overrides[get_db] = override_get_db
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    monkeypatch.setattr(seed_module, "engine", engine)
    monkeypatch.setattr(seed_module, "SessionLocal", TestingSessionLocal)
    yield
    if previous is not None:
        app.dependency_overrides[get_db] = previous
    else:
        app.dependency_overrides.pop(get_db, None)


client = TestClient(app)


# ---------- содержимое каталога ----------

def test_catalog_has_unique_titles():
    titles = [item["title"] for item in CATALOG]
    assert len(titles) == len(set(titles)) == 12


@pytest.mark.parametrize("item", CATALOG, ids=[item["title"] for item in CATALOG])
def test_catalog_item_is_complete(item):
    assert item["examples"], "у задачи должен быть хотя бы один пример"
    assert item["constraints"], "у задачи должны быть ограничения"
    assert set(item["starter_code"]) == set(LANGUAGES)
    assert all(code.strip() for code in item["starter_code"].values())
    for example in item["examples"]:
        assert example["input"] and example["output"]


@pytest.mark.parametrize("method,params,ret,expected", [
    ("twoSum", [("nums", "int[]"), ("target", "int")], "int[]",
     "def twoSum(self, nums: List[int], target: int) -> List[int]:"),
    ("isValid", [("s", "string")], "bool", "def isValid(self, s: str) -> bool:"),
    ("levelOrder", [("root", "tree")], "int[][]",
     "def levelOrder(self, root: Optional[TreeNode]) -> List[List[int]]:"),
])
def test_starter_code_python_signature(method, params, ret, expected):
    assert expected in starter_code(method, params, ret)["python"]


def test_starter_code_matches_task_in_every_language():
    code = starter_code("twoSum", [("nums", "int[]"), ("target", "int")], "int[]")
    assert "public int[] twoSum(int[] nums, int target)" in code["java"]
    assert "vector<int> twoSum(vector<int>& nums, int target)" in code["cpp"]
    assert "var twoSum = function(nums, target)" in code["javascript"]


# ---------- API ----------

def test_task_response_contains_statement_and_starter_code():
    seed_module.seed()
    task = client.get("/tasks/1").json()
    assert task["title"] == "Two Sum"
    assert task["examples"][0]["input"] == "nums = [2,7,11,15], target = 9"
    assert task["examples"][0]["output"] == "[0,1]"
    assert "10⁴" in task["constraints"][0]
    assert "def twoSum" in task["starter_code"]["python"]


def test_task_without_new_fields_returns_empty_lists():
    with TestingSessionLocal() as db:
        db.add(Task(title="Old", description="d", difficulty="Easy", topic="Arrays"))
        db.commit()
    task = client.get("/tasks/1").json()
    assert task["examples"] == []
    assert task["constraints"] == []
    assert task["starter_code"] == {}


# ---------- seed ----------

def test_seed_updates_existing_tasks_without_duplicates():
    seed_module.seed()
    with TestingSessionLocal() as db:
        task = db.query(Task).filter(Task.title == "Two Sum").one()
        task.description = "old text"
        task.starter_code = None
        db.commit()
    assert seed_module.seed() == 0
    with TestingSessionLocal() as db:
        assert db.query(Task).count() == len(CATALOG)
        task = db.query(Task).filter(Task.title == "Two Sum").one()
        assert task.description.startswith("Given an array of integers nums")
        assert "python" in task.starter_code


def test_seed_adds_missing_columns_to_old_table():
    with engine.begin() as conn:
        conn.execute(text("DROP TABLE submissions"))
        conn.execute(text("DROP TABLE tasks"))
        conn.execute(text(
            "CREATE TABLE tasks (id INTEGER PRIMARY KEY, title VARCHAR(100) NOT NULL, "
            "description TEXT NOT NULL, difficulty VARCHAR(20), created_by INTEGER)"
        ))
        conn.execute(text("INSERT INTO tasks (title, description, difficulty) VALUES ('Two Sum', 'old', 'Easy')"))
    seed_module.seed()
    columns = {col["name"] for col in inspect(engine).get_columns("tasks")}
    assert {"topic", "examples", "constraints", "starter_code"} <= columns
    with TestingSessionLocal() as db:
        assert db.query(Task).count() == len(CATALOG)
        assert db.query(Task).filter(Task.title == "Two Sum").one().starter_code["python"]


# ---------- проверка: шаблон без изменений не принимается ----------

def make_task():
    return Task(id=1, title="Two Sum", description="d", difficulty="Easy", topic="Arrays",
                starter_code=starter_code("twoSum", [("nums", "int[]"), ("target", "int")], "int[]"))


def test_judge_rejects_unchanged_template():
    task = make_task()
    result = PlaceholderJudge().evaluate(task, "python", task.starter_code["python"])
    assert result.status == "wrong_answer"


def test_judge_accepts_changed_template():
    task = make_task()
    code = task.starter_code["python"].replace("pass", "return [0, 1]")
    assert PlaceholderJudge().evaluate(task, "python", code).status == "accepted"
