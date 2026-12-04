# ЛР5: стандартные зависимости пока создаёт сам сервис.
# Перенесите их сюда, сохранив явно переданные объекты.
from app.services.authorization_service import AuthorizationService
from app.domain.decision_rules import FirstFailureRule, PriorityFailureRule

def build_service(rule=None):
    return AuthorizationService(rule)
