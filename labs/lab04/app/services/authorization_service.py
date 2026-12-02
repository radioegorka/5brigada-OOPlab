from app.domain.authorization import AuthorizationRequest
from app.domain.decision_rules import FirstFailureRule
from app.support.types import validate_authorization


class AuthorizationService:
    def __init__(self, rule=None):
        if rule is None:
            rule = FirstFailureRule()

        self._rule = rule

    def authorize(self, request):
        result = self._rule.decide(request)
        return validate_authorization(request, result)

    def failure_count(self, request):
        return len(request.failed_checks()) if request.failed_checks() else 0


def make_entity(*args, **kwargs):
    return AuthorizationRequest(*args, **kwargs)


def invoke(service, method, *args, **kwargs):
    return getattr(service, method)(*args, **kwargs)


def view(entity):
    return {
        "transaction_id": entity.transaction_id,
        "checks": entity.checks
    }


def new_service():
    return AuthorizationService()
