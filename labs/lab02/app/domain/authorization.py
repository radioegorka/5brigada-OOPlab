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

        if len(checks) != len(CHECK_NAMES):
            raise DomainError("INVALID_CONTEXT")

        seen_names = set()
        for check in checks:
            if not isinstance(check, NamedCheck):
                raise DomainError("INVALID_CONTEXT")

            name = check.name
            if name not in CHECK_NAMES or name in seen_names:
                raise DomainError("INVALID_CONTEXT")

            seen_names.add(name)

        object.__setattr__(self, "checks", checks)

    def failed_checks(self):
        return tuple(check for check in self.checks if not check.result.allowed)


@dataclass(frozen=True)
class AuthorizationResult:
    approved: bool
    reason: str | None
    failed_codes: tuple

    def __post_init__(self):
        if type(self.approved) is not bool:
            raise DomainError("INVALID_RESULT")

        try:
            codes = tuple(self.failed_codes)
        except TypeError:
            raise DomainError("INVALID_RESULT")

        if self.approved:
            if self.reason is not None or len(codes) != 0:
                raise DomainError("INVALID_RESULT")
        else:
            if not isinstance(self.reason, str) or self.reason.strip() == "":
                raise DomainError("INVALID_RESULT")

            if len(codes) == 0 or codes[0] != self.reason:
                raise DomainError("INVALID_RESULT")

            for code in codes:
                if not isinstance(code, str) or code.strip() == "":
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
