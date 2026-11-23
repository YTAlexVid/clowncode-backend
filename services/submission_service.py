from logging_config import logger
from models.submission import Submission
from repositories.interfaces import ISubmissionRepository, ITaskRepository
from schemas.submission import SubmissionCreate
from services.exceptions import SubmissionNotFoundError, TaskNotFoundError
from services.judge import IJudge, JudgeResult


class SubmissionService:
    """Прием решений и получение результата проверки.

    Проверку выполняет IJudge (сейчас учебная заглушка), репозитории подставляются
    через конструктор, поэтому сервис тестируется без БД.
    """

    def __init__(
        self,
        submissions: ISubmissionRepository,
        tasks: ITaskRepository,
        judge: IJudge,
    ):
        self.submissions = submissions
        self.tasks = tasks
        self.judge = judge

    def create_submission(self, data: SubmissionCreate, user_id: int):
        logger.info(f"Submission: user={user_id} task={data.task_id} lang={data.language}")
        task = self.tasks.get_by_id(data.task_id)
        if task is None:
            logger.warning(f"Submission for unknown task id={data.task_id}")
            raise TaskNotFoundError()

        result = self.judge.evaluate(task, data.language, data.code)
        submission = Submission(
            user_id=user_id,
            task_id=task.id,
            code=data.code,
            language=data.language,
            status=result.status,
        )
        submission = self.submissions.add(submission)
        logger.info(f"Submission id={submission.id} judged: {result.status} ({result.passed}/{result.total})")
        return submission, result

    def history(self, user_id: int, **filters):
        return self.submissions.history(user_id, **filters)

    def statistics(self, user_id: int):
        return self.submissions.statistics(user_id)

    def get_submission(self, submission_id: int, user_id: int):
        logger.debug(f"Fetching submission id={submission_id} for user={user_id}")
        submission = self.submissions.get_by_id(submission_id)
        # чужие решения не раскрываем: для них тоже 404
        if submission is None or submission.user_id != user_id:
            logger.warning(f"Submission not found or foreign: id={submission_id} user={user_id}")
            raise SubmissionNotFoundError()
        task = self.tasks.get_by_id(submission.task_id)
        result: JudgeResult = self.judge.evaluate(task, submission.language, submission.code)
        return submission, result
