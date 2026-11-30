import json
import re

from sqlalchemy import Text, cast, func, literal_column
from sqlalchemy.dialects.postgresql import JSONB, REGCONFIG

SEARCH_CONFIG = literal_column("'simple'", type_=REGCONFIG)
_SPACE = literal_column("' '", type_=Text)
_EMPTY = literal_column("''", type_=Text)
_JSON_EMPTY = literal_column("'[]'::jsonb", type_=JSONB)
_JSON_STRINGS = literal_column("""'["string"]'::jsonb""", type_=JSONB)


def task_search_vector(task):
    """Index only text visible in the public task description."""
    title = func.setweight(func.to_tsvector(SEARCH_CONFIG, task.title), literal_column("'A'"))
    body = func.coalesce(task.description, _EMPTY) + _SPACE + func.coalesce(task.topic, _EMPTY)
    description = func.setweight(func.to_tsvector(SEARCH_CONFIG, body), literal_column("'B'"))
    examples = func.coalesce(cast(task.examples, JSONB), _JSON_EMPTY)
    constraints = func.coalesce(cast(task.constraints, JSONB), _JSON_EMPTY)
    return (
        title.op("||")(description)
        .op("||")(func.jsonb_to_tsvector(SEARCH_CONFIG, examples, _JSON_STRINGS))
        .op("||")(func.jsonb_to_tsvector(SEARCH_CONFIG, constraints, _JSON_STRINGS))
    )


def sqlite_search_rank(query, title, description, topic, examples, constraints):
    def words(value):
        return re.findall(r"[^\W_]+", value.casefold())

    public_examples = [
        value
        for example in json.loads(examples or "null") or []
        if isinstance(example, dict)
        for value in example.values()
        if isinstance(value, str)
    ]
    public_constraints = [
        value for value in json.loads(constraints or "null") or [] if isinstance(value, str)
    ]
    title_words = words(title)
    body_words = words(" ".join([description, topic or "", *public_examples, *public_constraints]))
    terms = set(words(query))
    if not terms or not terms.issubset(set(title_words) | set(body_words)):
        return 0
    return sum(3 * title_words.count(term) + body_words.count(term) for term in terms)
