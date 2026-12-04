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

from types import SimpleNamespace
from app.services.authorization_service import AuthorizationService
from app.domain.authorization import AuthorizationResult

def test_progression_extra_lab05(monkeypatch):
    def authorize(self, request):
        return AuthorizationResult.allow() if request.transaction_id == "OK" else AuthorizationResult.deny(("X",))
    monkeypatch.setattr(AuthorizationService, "authorize", authorize)
    service = object.__new__(AuthorizationService)
    requests = [SimpleNamespace(transaction_id=x) for x in ("OK", "BAD", "BAD")]
    summary = service.batch_summary(requests)
    assert len(summary["results"]) == 3
    assert summary["approved"] == 1 and summary["denied"] == 2
    assert summary["reasons"] == ("X",)
