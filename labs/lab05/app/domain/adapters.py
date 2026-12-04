from app.domain.decision_rules import AuthorizationRule
from app.domain.authorization import AuthorizationResult

class LegacyDecisionAdapter(AuthorizationRule):
    def __init__(self,legacy):self._legacy=legacy
    def decide(self,request):
        raise NotImplementedError("Бонус: локальное решение")
