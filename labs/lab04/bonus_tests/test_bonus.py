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

def test_failed_checks_computed_once():
    from app.domain.authorization import AuthorizationRequest
    from app.support.types import NamedCheck,CHECK_NAMES
    calls=[]
    class Request(AuthorizationRequest):
        def failed_checks(self):
            calls.append(1)
            return super().failed_checks()
    item=Request("T",[NamedCheck(n,CheckResult(False,"X")) for n in CHECK_NAMES])
    assert api.create().failure_count(item)==6
    assert len(calls)==1
