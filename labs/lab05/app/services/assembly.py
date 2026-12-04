from app.services.authorization_service import AuthorizationService
from app.domain.decision_rules import FirstFailureRule


def build_service(rule=None):
    if rule is None:
        rule = FirstFailureRule()

    return AuthorizationService(rule)
