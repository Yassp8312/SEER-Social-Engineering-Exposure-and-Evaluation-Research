"""Common utilities for CLI commands."""

from typing import Generator

from seer.infrastructure.database.session import get_session


def get_db_session() -> Generator:
    """Get database session for CLI commands."""
    yield from get_session()
