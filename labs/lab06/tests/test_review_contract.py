import pytest
from decimal import Decimal
from datetime import date, datetime, timezone, timedelta
from app import api
from app.support.errors import DomainError


def assert_code(code, action):
    with pytest.raises(DomainError) as caught:
        action()
    assert caught.value.code == code

from app.support.types import money

from app.domain.authorization import AuthorizationRequest, AuthorizationResult
from app.support.types import NamedCheck, CheckResult, CHECK_NAMES

@pytest.mark.parametrize("args",[(True,None,("X",)),(1,None,()),(False,"X",()),(False,"X",("X",""))])
def test_review_result_rejects_inconsistent_form(args):
    assert_code("INVALID_RESULT",lambda:AuthorizationResult(*args))

def test_review_request_is_read_only_and_rejects_malformed_check():
    checks = [NamedCheck(n,CheckResult(True)) for n in CHECK_NAMES]
    item = AuthorizationRequest("T",checks)
    with pytest.raises((AttributeError,TypeError)): item.checks = ()
    checks[-1] = None
    assert_code("INVALID_CONTEXT",lambda:AuthorizationRequest("T",checks))

def test_review_priority_uses_names_not_input_position():
    from app.domain.decision_rules import PriorityFailureRule, FirstFailureRule
    values = [NamedCheck(n,CheckResult(False,n)) for n in reversed(CHECK_NAMES)]
    item = AuthorizationRequest("T",values)
    assert FirstFailureRule().decide(item).reason == "FRAUD"
    assert PriorityFailureRule().decide(item).reason == "CUSTOMER"

def test_review_valid_control_policy_called_once():
    from app.domain.decision_rules import AuthorizationRule
    from app.services.authorization_service import AuthorizationService
    calls = []
    class LastFailure(AuthorizationRule):
        def decide(self,item):
            calls.append(item)
            return AuthorizationResult.deny((item.failed_checks()[-1].result.code,))
    values = [NamedCheck(n,CheckResult(False,n)) for n in CHECK_NAMES]
    item = AuthorizationRequest("T",values)
    assert AuthorizationService(LastFailure()).authorize(item).reason == "FRAUD"
    assert calls == [item]
