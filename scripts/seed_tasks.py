"""Загрузка стартового каталога задач в БД.

Запуск из корня backend:  python scripts/seed_tasks.py
Скрипт идемпотентный: задача с таким же названием повторно не добавляется.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from database import Base, SessionLocal, engine  # noqa: E402
import models  # noqa: E402,F401 — регистрирует ORM-модели
from logging_config import logger  # noqa: E402
from models.task import Task  # noqa: E402

TASKS = [
    ("Two Sum", "Easy", "Arrays",
     "Given an array of integers nums and an integer target, return the indices of the two numbers "
     "such that they add up to target. Each input has exactly one solution; do not use the same element twice."),
    ("Valid Parentheses", "Easy", "Stack",
     "Given a string containing only the characters ()[]{}, determine whether the brackets are closed "
     "in the correct order and by the correct type."),
    ("Merge Sorted Arrays", "Easy", "Arrays",
     "Merge two sorted integer arrays into one sorted array and return it."),
    ("Climbing Stairs", "Easy", "DP",
     "You are climbing a staircase of n steps and can take 1 or 2 steps at a time. "
     "In how many distinct ways can you reach the top?"),
    ("Longest Substring Without Repeating", "Medium", "Strings",
     "Given a string s, find the length of the longest substring that contains no repeating characters."),
    ("Binary Tree Level Order", "Medium", "Trees",
     "Given the root of a binary tree, return the level order traversal of its nodes' values "
     "(from left to right, level by level)."),
    ("Coin Change", "Medium", "DP",
     "Given coin denominations and a target amount, return the fewest coins needed to make up that amount, "
     "or -1 if it is impossible."),
    ("3Sum", "Medium", "Arrays",
     "Given an integer array nums, return all unique triplets that sum to zero."),
    ("Word Break", "Medium", "DP",
     "Given a string s and a dictionary of words, determine whether s can be split into a "
     "space-separated sequence of dictionary words."),
    ("Serialize Binary Tree", "Hard", "Trees",
     "Design an algorithm to serialize a binary tree to a string and deserialize that string back "
     "to the original tree."),
    ("Edit Distance", "Hard", "DP",
     "Given two strings word1 and word2, return the minimum number of insert, delete and replace "
     "operations needed to convert word1 to word2."),
    ("Median of Two Sorted Arrays", "Hard", "Arrays",
     "Given two sorted arrays, return the median of the combined data in O(log(m+n)) time."),
]


def seed() -> int:
    Base.metadata.create_all(bind=engine)
    added = 0
    with SessionLocal() as db:
        existing = {title for (title,) in db.query(Task.title).all()}
        for title, difficulty, topic, description in TASKS:
            if title in existing:
                logger.debug(f"Seed: task already exists: {title}")
                continue
            db.add(Task(title=title, difficulty=difficulty, topic=topic, description=description))
            added += 1
        db.commit()
    logger.info(f"Seed finished: added {added} of {len(TASKS)} tasks")
    return added


if __name__ == "__main__":
    print(f"Added tasks: {seed()}")
