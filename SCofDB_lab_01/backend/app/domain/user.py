"""Доменная сущность пользователя."""
from logging import raiseExceptions
import re
import uuid
from datetime import datetime
from dataclasses import dataclass
from .exceptions import InvalidEmailError


# TODO: Реализовать класс User
# - Использовать @dataclass
# - Поля: email, name, id, created_at
# - Реализовать валидацию email в __post_init__
# - Regex: r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"

@dataclass
class User:
    email: str
    name: str
    id: uuid.UUID
    created_at: datetime

    def __post_init__(self):
        regex = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
        if not re.match(regex, self.email):
            raiseExceptions(InvalidEmailError(self.email))
