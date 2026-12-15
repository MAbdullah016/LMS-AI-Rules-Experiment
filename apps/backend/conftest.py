# import os

# os.environ.setdefault(
#     "DJANGO_SETTINGS_MODULE",
#     "config.settings.base",
# )

# import django

# django.setup()

import os

import pytest

os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "config.settings.base",
)

import django

django.setup()


@pytest.fixture(autouse=True)
def enable_django_db(db):
    pass