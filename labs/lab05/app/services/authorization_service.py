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

    def authorize_batch(self, requests):
        results = []

        for request in requests:
            results.append(self.authorize(request))

        return tuple(results)

    def batch_summary(self, requests):
        results = self.authorize_batch(requests)
        approved = 0
        denied = 0
        reasons = []

        for result in results:
            if result.approved:
                approved += 1
            else:
                denied += 1

                if result.reason not in reasons:
                    reasons.append(result.reason)

        return {
            "results": results,
            "approved": approved,
            "denied": denied,
            "reasons": tuple(reasons)
        }


def make_entity(*args, **kwargs):
    return AuthorizationRequest(*args, **kwargs)


def invoke(service, method, *args, **kwargs):
    return getattr(service, method)(*args, **kwargs)


def view(entity):
    return {
        "transaction_id": entity.transaction_id,
        "checks": entity.checks
    }