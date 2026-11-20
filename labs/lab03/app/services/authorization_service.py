from app.domain.authorization import AuthorizationRequest
from app.domain.decision_rules import FirstFailureRule
from app.support.types import validate_authorization


class AuthorizationService:
    def __init__(self, rule=None):
        if rule is None:
            rule = FirstFailureRule()

        self.rule = rule

    def authorize(self, request):
        result = self.rule.decide(request)
        validate_authorization(request, result)
        return result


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