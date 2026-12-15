"""
NOT EXECUTED IN THIS SANDBOX. SQLite here is a development-only default —
per the brief, no production database has been specified yet ("don't
present SQLite as your boss's requirement unless he specifically said
that"). Swap DATABASES below for Postgres/MySQL/whatever is chosen once
that decision is made; nothing else in the project depends on which one.
"""
from .base import *  # noqa: F401,F403
from .base import BASE_DIR

DEBUG = True

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}
