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


class CollectFailuresRule(AuthorizationRule):
    def __init__(self, order=None):
        if order is None:
            order = PRIORITY

        try:
            order = tuple(order)
            valid = (
                len(order) == len(CHECK_NAMES)
                and set(order) == set(CHECK_NAMES)
            )
        except TypeError:
            raise DomainError("INVALID_CONFIG") from None

        if not valid:
            raise DomainError("INVALID_CONFIG")

        self._order = order

    def decide(self, request):
        failures = {
            check.name: check.result.code
            for check in request.failed_checks()
        }
        codes = []

        for name in self._order:
            if name in failures:
                code = failures[name]

                if code not in codes:
                    codes.append(code)

        if not codes:
            return AuthorizationResult.allow()

        return AuthorizationResult.deny(tuple(codes))


class PreferredFailureRule(AuthorizationRule):
    def __init__(self, preferred_name):
        if preferred_name not in CHECK_NAMES:
            raise DomainError("INVALID_CONFIG")

        self._preferred_name = preferred_name

    def decide(self, request):
        failures = request.failed_checks()

        if not failures:
            return AuthorizationResult.allow()

        for check in failures:
            if check.name == self._preferred_name:
                return AuthorizationResult.deny((check.result.code,))

        return AuthorizationResult.deny((failures[0].result.code,))