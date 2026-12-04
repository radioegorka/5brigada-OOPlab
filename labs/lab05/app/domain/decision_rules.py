from abc import ABC, abstractmethod
from app.domain.authorization import AuthorizationResult
from app.support.types import PRIORITY, CHECK_NAMES
from app.support.errors import DomainError


class AuthorizationRule(ABC):
    @abstractmethod
    def decide(self, request):
        raise NotImplementedError


class FirstFailureRule(AuthorizationRule):
    def decide(self, request):
        failures = request.failed_checks()
        if not failures:
            return AuthorizationResult.allow()
        return AuthorizationResult.deny((failures[0].result.code,))


class PriorityFailureRule(AuthorizationRule):
    def __init__(self):
        self._order = PRIORITY

    def decide(self, request):
        failures = {check.name: check.result.code for check in request.failed_checks()}
        for name in self._order:
            if name in failures:
                return AuthorizationResult.deny((failures[name],))
        return AuthorizationResult.allow()
