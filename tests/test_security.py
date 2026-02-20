"""Tests for security.is_allowed whitelist enforcement."""

import pytest

from anticlaw.security import is_allowed


class _FakeSettings:
    allowed_user_ids: list[int]

    def __init__(self, ids: list[int]) -> None:
        self.allowed_user_ids = ids


def test_allowed_user_is_permitted():
    settings = _FakeSettings([111222333, 444555666])
    assert is_allowed(111222333, settings) is True  # type: ignore[arg-type]


def test_second_user_in_list_is_permitted():
    settings = _FakeSettings([111222333, 444555666])
    assert is_allowed(444555666, settings) is True  # type: ignore[arg-type]


def test_unknown_user_is_denied():
    settings = _FakeSettings([111222333])
    assert is_allowed(999999999, settings) is False  # type: ignore[arg-type]


def test_empty_whitelist_denies_all():
    settings = _FakeSettings([])
    assert is_allowed(111222333, settings) is False  # type: ignore[arg-type]
