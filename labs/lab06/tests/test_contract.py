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

from app.support.types import NamedCheck,CHECK_NAMES

def checks_values(failures=None):
    failures=failures or {}
    return [NamedCheck(name,CheckResult(name not in failures,failures.get(name))) for name in CHECK_NAMES]

def request(failures=None):return api.make("TX-1",checks_values(failures))

def test_allow_and_decline():
    service=api.create()
    yes=invoke(service,"authorize",request())
    assert (yes.approved,yes.reason,yes.failed_codes)==(True,None,())
    no=invoke(service,"authorize",request({"FUNDS":"INSUFFICIENT_FUNDS"}))
    assert (no.approved,no.reason,no.failed_codes)==(False,"INSUFFICIENT_FUNDS",("INSUFFICIENT_FUNDS",))

def test_requests_are_independent_and_not_mutated():
    service=api.create()
    invoke(service,"authorize",request({"FUNDS":"INSUFFICIENT_FUNDS"}))
    safe=request()
    before=api.view(safe)
    assert invoke(service,"authorize",safe).approved
    assert api.view(safe)==before

from app.domain.authorization import AuthorizationRequest,AuthorizationResult

def test_checks_complete_unique_and_known():
    values=checks_values()
    error("INVALID_CONTEXT",lambda:AuthorizationRequest("T",values[:-1]))
    error("INVALID_CONTEXT",lambda:AuthorizationRequest("T",values[:-1]+[values[0]]))
    error("INVALID_CONTEXT",lambda:AuthorizationRequest("T",values[:-1]+[NamedCheck("OTHER",CheckResult(True))]))
    assert len(AuthorizationRequest("T",list(reversed(values))).checks)==6

def test_request_and_result_copy_containers():
    values=checks_values()
    item=AuthorizationRequest("T",values)
    values.clear()
    assert len(item.checks)==6
    codes=["X"]
    result=AuthorizationResult(False,"X",codes)
    codes.clear()
    assert result.failed_codes==("X",)

@pytest.mark.parametrize("args",[(False,None,()),(True,"X",("X",)),(False,"X",("Y",))])
def test_result_consistency(args):
    error("INVALID_RESULT",lambda:AuthorizationResult(*args))

from app.domain.decision_rules import AuthorizationRule,FirstFailureRule,PriorityFailureRule

def test_abc_is_abstract():
    with pytest.raises(TypeError):AuthorizationRule()

def test_first_and_priority_choose_different_real_failures():
    item=request({"FUNDS":"INSUFFICIENT_FUNDS","FRAUD":"FRAUD_DECLINED"})
    assert FirstFailureRule().decide(item).failed_codes==("INSUFFICIENT_FUNDS",)
    assert PriorityFailureRule().decide(item).failed_codes==("FRAUD_DECLINED",)
    assert FirstFailureRule().decide(request()).approved
    assert PriorityFailureRule().decide(request()).approved

from app.services.authorization_service import AuthorizationService

def test_injected_policy_is_used():
    item=request({"FUNDS":"INSUFFICIENT_FUNDS","FRAUD":"FRAUD_DECLINED"})
    assert AuthorizationService(PriorityFailureRule()).authorize(item).reason=="FRAUD_DECLINED"
    assert AuthorizationService(FirstFailureRule()).authorize(item).reason=="INSUFFICIENT_FUNDS"

def test_invalid_approval_or_invented_reason_is_rejected():
    class Wrong(AuthorizationRule):
        def decide(self,item):return AuthorizationResult.allow()
    class Invented(AuthorizationRule):
        def decide(self,item):return AuthorizationResult.deny(("INVENTED",))
    item=request({"FUNDS":"INSUFFICIENT_FUNDS"})
    error("INVALID_RESULT",lambda:AuthorizationService(Wrong()).authorize(item))
    error("INVALID_RESULT",lambda:AuthorizationService(Invented()).authorize(item))

def test_policy_failure_is_not_approval():
    class Broken(AuthorizationRule):
        def decide(self,item):raise DomainError("RULE_FAILED")
    error("RULE_FAILED",lambda:AuthorizationService(Broken()).authorize(request()))

from app.domain.decision_rules import CollectFailuresRule

def test_collect_order_and_deduplication():
    item=request({"FUNDS":"INSUFFICIENT_FUNDS","FRAUD":"FRAUD_DECLINED"})
    result=CollectFailuresRule().decide(item)
    assert result.failed_codes==("FRAUD_DECLINED","INSUFFICIENT_FUNDS")
    assert result.reason=="FRAUD_DECLINED"
    assert CollectFailuresRule().decide(request({"FUNDS":"X","LIMITS":"X"})).failed_codes==("X",)
    assert CollectFailuresRule().decide(request()).approved

def test_collect_is_registered():
    result=api.create().authorize(request({"FUNDS":"F","FRAUD":"R"}))
    assert result.failed_codes==("R","F")
