from app.services.authorization_service import AuthorizationService
from app.domain.decision_rules import CollectFailuresRule


def build_service(rule=None):
    if rule is None:
        rule = CollectFailuresRule()

    return AuthorizationService(rule)
