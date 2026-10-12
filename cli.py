"""Консольное приложение backend для CRUD-операций над пользователями.

Работает через тот же сервисный слой (UserService), что и REST API,
и печатает результат в формате JSON.

Примеры:
    python cli.py create --username alex --email alex@example.com --password secret123
    python cli.py list
    python cli.py get 1
    python cli.py update 1 --username alex2
    python cli.py delete 1
    python cli.py demo        # полный цикл CRUD одной командой
"""
import argparse
import json
import sys

from loguru import logger

import logging_config  # noqa: F401
from database import Base, SessionLocal, engine
import models  # noqa: F401
from repositories.user_repository import SqlAlchemyUserRepository
from schemas.user import UserCreate, UserResponse, UserUpdate
from services.exceptions import UserAlreadyExistsError, UserNotFoundError
from services.user_service import UserService

# В консоли выводим только JSON, поэтому логи пишем в файл.
logger.remove()
logger.add("logs/cli.log", rotation="10 MB", level="DEBUG")


def to_dict(user) -> dict:
    return json.loads(UserResponse.model_validate(user).model_dump_json())


def show(data) -> None:
    print(json.dumps(data, ensure_ascii=False, indent=2))


def run_command(service: UserService, args) -> None:
    if args.command == "create":
        show(to_dict(service.create_user(
            UserCreate(username=args.username, email=args.email, password=args.password)
        )))
    elif args.command == "list":
        show([to_dict(u) for u in service.list_users(skip=args.skip, limit=args.limit)])
    elif args.command == "get":
        show(to_dict(service.get_user(args.user_id)))
    elif args.command == "update":
        show(to_dict(service.update_user(
            args.user_id, UserUpdate(username=args.username, email=args.email)
        )))
    elif args.command == "delete":
        service.delete_user(args.user_id)
        show({"status": "deleted", "id": args.user_id})


def run_demo(service: UserService) -> None:
    print("# CREATE")
    user = service.create_user(UserCreate(
        username="demo_user", email="demo@example.com", password="secret123"))
    show(to_dict(user))

    print("# READ (list)")
    show([to_dict(u) for u in service.list_users()])

    print(f"# READ (id={user.id})")
    show(to_dict(service.get_user(user.id)))

    print(f"# UPDATE (id={user.id})")
    show(to_dict(service.update_user(user.id, UserUpdate(username="demo_user_renamed"))))

    print(f"# DELETE (id={user.id})")
    service.delete_user(user.id)
    show({"status": "deleted", "id": user.id})

    print("# READ (list) after delete")
    show([to_dict(u) for u in service.list_users()])


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="ClownCode: CRUD для пользователей (JSON)")
    sub = parser.add_subparsers(dest="command", required=True)

    create = sub.add_parser("create", help="создать пользователя")
    create.add_argument("--username", required=True)
    create.add_argument("--email", required=True)
    create.add_argument("--password", required=True)

    lst = sub.add_parser("list", help="список пользователей")
    lst.add_argument("--skip", type=int, default=0)
    lst.add_argument("--limit", type=int, default=100)

    get = sub.add_parser("get", help="получить пользователя по id")
    get.add_argument("user_id", type=int)

    upd = sub.add_parser("update", help="обновить пользователя")
    upd.add_argument("user_id", type=int)
    upd.add_argument("--username")
    upd.add_argument("--email")

    dele = sub.add_parser("delete", help="удалить пользователя")
    dele.add_argument("user_id", type=int)

    sub.add_parser("demo", help="показать полный цикл CRUD")
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        service = UserService(SqlAlchemyUserRepository(db))
        if args.command == "demo":
            run_demo(service)
        else:
            run_command(service, args)
        return 0
    except UserNotFoundError:
        show({"error": "User not found"})
        return 1
    except UserAlreadyExistsError:
        show({"error": "User with this email or username already exists"})
        return 1
    finally:
        db.close()


if __name__ == "__main__":
    sys.exit(main())
