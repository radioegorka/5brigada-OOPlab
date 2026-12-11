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

from app.domain.authorization import AuthorizationResult
from app.domain.decision_rules import AuthorizationRule

def test_progression_false_dependency_is_not_replaced():
    calls = []
    class Once(AuthorizationRule):
        def __bool__(self): return False
        def decide(self, request):
            calls.append(request)
            if len(calls) == 1: raise DomainError("TEMPORARY")
            return AuthorizationResult.allow()
    request = AuthorizationRequest("T", [NamedCheck(n, CheckResult(True)) for n in CHECK_NAMES])
    service = api.create(rule=Once())
    code("TEMPORARY", lambda: service.authorize(request))
    assert len(calls) == 1
    assert service.authorize(request).approved and calls == [request, request]

from app.domain.decision_rules import CollectFailuresRule
from app.support.types import PRIORITY

def test_progression_collect_priority_is_instance_configuration():
    request = AuthorizationRequest("T", [NamedCheck(n, CheckResult(False, n)) for n in CHECK_NAMES])
    order = list(reversed(PRIORITY))
    other = CollectFailuresRule(order)
    order.clear()
    assert other.decide(request).failed_codes == tuple(reversed(PRIORITY))
    assert CollectFailuresRule().decide(request).failed_codes == tuple(PRIORITY)
    assert api.create(rule=other).authorize(request).reason == tuple(reversed(PRIORITY))[0]
    code("INVALID_CONFIG", lambda: CollectFailuresRule(()))
    code("INVALID_CONFIG", lambda: CollectFailuresRule([PRIORITY[0]] * len(PRIORITY)))

from app.domain.decision_rules import PreferredFailureRule
from app.domain.authorization import AuthorizationRequest
from app.support.types import NamedCheck, CheckResult, CHECK_NAMES

def test_progression_extra_lab06():
    checks = tuple(NamedCheck(n, CheckResult(False, n) if n in ("CUSTOMER", "MERCHANT") else CheckResult(True))
                   for n in CHECK_NAMES)
    request = AuthorizationRequest("T", checks)
    assert PreferredFailureRule("MERCHANT").decide(request).reason == "MERCHANT"
    assert PreferredFailureRule("FUNDS").decide(request).reason == "CUSTOMER"
    code("INVALID_CONFIG", lambda: PreferredFailureRule("UNKNOWN"))
