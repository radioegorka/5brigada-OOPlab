from app.services.authorization_service import AuthorizationService
from app.domain.decision_rules import FirstFailureRule, PriorityFailureRule

def build_service(rule=None):
    return AuthorizationService(FirstFailureRule() if rule is None else rule)
