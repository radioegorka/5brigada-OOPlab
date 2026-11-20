from app.domain.authorization import AuthorizationRequest, AuthorizationResult
from app.support.types import validate_authorization


class AuthorizationService:
    def authorize(self, request):
        failures = request.failed_checks()
        result = AuthorizationResult.deny((failures[0].result.code,)) if failures else AuthorizationResult.allow()
        return validate_authorization(request, result)

def make_entity(*args, **kwargs):
    return AuthorizationRequest(*args, **kwargs)


def invoke(service, method, *args, **kwargs):
    return getattr(service, method)(*args, **kwargs)


def view(entity):
    return {'transaction_id': entity.transaction_id, 'checks': entity.checks}



def new_service():
    return AuthorizationService()
