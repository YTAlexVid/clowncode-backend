from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List

from models.task import Task

TESTS_PER_TASK = 5
MIN_CODE_LENGTH = 20


@dataclass
class TestCaseResult:
    __test__ = False  # не тестовый класс для pytest

    name: str
    passed: bool
    expected: str
    actual: str


@dataclass
class JudgeResult:
    status: str  # accepted | wrong_answer
    runtime_ms: int
    tests: List[TestCaseResult]

    @property
    def passed(self) -> int:
        return sum(1 for t in self.tests if t.passed)

    @property
    def total(self) -> int:
        return len(self.tests)


class IJudge(ABC):
    """Проверяющая система. Сервис решений зависит только от этого интерфейса."""

    @abstractmethod
    def evaluate(self, task: Task, language: str, code: str) -> JudgeResult:
        ...


class PlaceholderJudge(IJudge):
    """Учебная заглушка проверки.

    Код НЕ выполняется (изолированной песочницы для запуска чужого кода в проекте нет).
    Решение считается неверным, если оно пустое/слишком короткое, совпадает с шаблоном
    задачи или в нем остался маркер TODO; иначе принимается. Результат зависит только от входных
    данных, поэтому его можно воспроизвести при повторном чтении решения.
    Заменить на настоящий запуск тестов можно, подставив другую реализацию IJudge.
    """

    def evaluate(self, task: Task, language: str, code: str) -> JudgeResult:
        stripped = "".join(code.split())
        starter = (getattr(task, "starter_code", None) or {}).get(language)
        is_template = bool(starter) and stripped == "".join(starter.split())
        solved = len(stripped) >= MIN_CODE_LENGTH and "TODO" not in code and not is_template
        tests = []
        for i in range(1, TESTS_PER_TASK + 1):
            passed = solved or i <= 2
            tests.append(
                TestCaseResult(
                    name=f"Test case {i}",
                    passed=passed,
                    expected="expected output",
                    actual="expected output" if passed else "no result",
                )
            )
        return JudgeResult(
            status="accepted" if solved else "wrong_answer",
            runtime_ms=56 if solved else 12,
            tests=tests,
        )
