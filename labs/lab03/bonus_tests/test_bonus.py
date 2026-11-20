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

def test_custom_priority_is_permutation():
    from app.domain.decision_rules import PriorityFailureRule
    from app.support.types import CHECK_NAMES
    error("INVALID_CONFIG",lambda:PriorityFailureRule(order=("FUNDS",)))
    assert PriorityFailureRule(order=CHECK_NAMES) is not None
