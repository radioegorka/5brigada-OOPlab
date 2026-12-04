import pytest
from decimal import Decimal
from datetime import date, datetime, timezone, timedelta
from app import api
from app.support.errors import DomainError
from app.support.types import Repository, CheckResult, Money, money


def error(code, operation):
    with pytest.raises(DomainError) as caught:
        operation()
    assert caught.value.code == code


def invoke(service, method, *args, **kwargs):
    return api.call(service, method, *args, **kwargs)

def test_legacy_decision():
    from app.domain.adapters import LegacyDecisionAdapter
    from app.domain.authorization import AuthorizationRequest
    from app.support.types import NamedCheck,CHECK_NAMES
    class Legacy:
        def select_reason(self,checks):return "X"
    item=AuthorizationRequest("T",[NamedCheck(n,CheckResult(False,"X")) for n in CHECK_NAMES])
    assert LegacyDecisionAdapter(Legacy()).decide(item).failed_codes==("X",)
