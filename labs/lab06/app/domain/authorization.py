from dataclasses import dataclass
from app.support.types import identifier, NamedCheck, CHECK_NAMES
from app.support.errors import DomainError


@dataclass(frozen=True)
class AuthorizationRequest:
    transaction_id: str
    checks: tuple

    def __post_init__(self):
        identifier(self.transaction_id)
        checks = tuple(self.checks)
        if (len(checks) != 6 or any(not isinstance(check, NamedCheck) for check in checks)
                or {check.name for check in checks} != set(CHECK_NAMES)):
            raise DomainError("INVALID_CONTEXT")
        object.__setattr__(self, "checks", checks)

    def failed_checks(self):
        return tuple(check for check in self.checks if not check.result.allowed)


@dataclass(frozen=True)
class AuthorizationResult:
    approved: bool
    reason: str | None
    failed_codes: tuple

    def __post_init__(self):
        codes = tuple(self.failed_codes)
        if type(self.approved) is not bool:
            raise DomainError("INVALID_RESULT")
        if self.approved:
            if self.reason is not None or codes:
                raise DomainError("INVALID_RESULT")
        elif (not codes or not isinstance(self.reason, str) or not self.reason.strip()
              or codes[0] != self.reason or any(not isinstance(code,str) or not code.strip() for code in codes)):
            raise DomainError("INVALID_RESULT")
        object.__setattr__(self, "failed_codes", codes)

    @classmethod
    def allow(cls):
        return cls(True, None, ())

    @classmethod
    def deny(cls, codes):
        codes = tuple(codes)
        if not codes:
            raise DomainError("INVALID_RESULT")
        return cls(False, codes[0], codes)
