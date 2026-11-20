import pytest
from datetime import date, datetime, timezone
from decimal import Decimal
from app import api
from app.support.errors import DomainError


def code(expected, operation):
    with pytest.raises(DomainError) as caught:
        operation()
    assert caught.value.code == expected

from app.domain.authorization import AuthorizationRequest
from app.support.types import CHECK_NAMES, NamedCheck, CheckResult

def test_progression_authorization_does_not_cache_denial():
    service = api.create()
    good = AuthorizationRequest("OK", [NamedCheck(n, CheckResult(True)) for n in CHECK_NAMES])
    bad = AuthorizationRequest("BAD", [NamedCheck(n, CheckResult(False, "DENIED") if n == "CARD" else CheckResult(True)) for n in CHECK_NAMES])
    before = good.checks
    assert service.authorize(good).approved
    assert service.authorize(bad).reason == "DENIED"
    assert service.authorize(good).approved and good.checks == before
