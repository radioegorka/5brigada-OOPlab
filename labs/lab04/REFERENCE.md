# Authorization: справка для ЛР4

Авторизация объединяет уже полученные результаты шести проверок в одно решение. Отсутствующая проверка не считается разрешением.

Здесь перечислены типы текущей работы. Что требуется реализовать и какие файлы можно менять, указано в [TASK.md](TASK.md).

## Предметные объекты и исполнители

| Тип и конструктор | Публичные действия и свойства | Файл |
|---|---|---|
| `AuthorizationRequest(transaction_id, checks)` | `transaction_id`, `checks`, `failed_checks()` | `app/domain/authorization.py` |
| `AuthorizationResult(approved, reason, failed_codes)` | `approved`, `reason`, `failed_codes`, `allow()`, `deny(codes)` | `app/domain/authorization.py` |
| `AuthorizationRule()` | `decide(request)` | `app/domain/decision_rules.py` |
| `FirstFailureRule()` | `decide(request)` | `app/domain/decision_rules.py` |
| `PriorityFailureRule()` | `decide(request)` | `app/domain/decision_rules.py` |

Свойства читаются без скобок. Поля объекта-значения не меняются присваиванием; результат операции создаётся отдельно. Для наследника без собственного конструктора показаны аргументы конструктора базового класса.

## Вызов сервиса

| Метод | Сигнатура |
|---|---|
| `__init__` | `AuthorizationService(rule=None)` |
| `authorize` | `authorize(request)` |
| `failure_count` | `failure_count(request)` |

`app/api.py` — готовая внешняя граница; не изменяйте её. Вызов попадает в сервис из указанного модуля. Подробные примеры создания входных объектов находятся в открытых тестах текущей папки.

Состав исполнителей в этой заготовке задан. Функция сборки уже готова; `app/services/assembly.py` не меняется. Задача — реализовать общий вызов и распределить поведение между указанными объектами.

## Готовые результаты и ошибки

`DomainError` находится в `app/support/errors.py`; код доступен через `error.code`. В разрешённых методах используйте готовые проверки, а не новую иерархию исключений.

Обязательные имена: `CUSTOMER`, `CARD`, `MERCHANT`, `FUNDS`, `LIMITS`, `FRAUD`. `NamedCheck(name, result)` содержит имя и готовый `CheckResult`. Приоритет задаёт `PRIORITY`, а не позиция проверки во входном списке. `validate_authorization()` проверяет согласованность ответа с запросом.

## Переходная реализация

В starter тела `AuthorizationRequest.failed_checks` вызывают временные `legacy_l4_*`. Эти функции выполняются и позволяют проверить прежнее поведение. Они не являются новым интерфейсом: в итоговом решении реализация находится в объекте-владельце, а временные функции удалены.

## Проверка поведения

`tests/test_contract.py` и `tests/test_review_contract.py` проверяют предметные правила. `tests/test_progression.py` проверяет последовательности обращений и настройки текущей работы. Ни один результат теста не является командой менять защищённый API или тесты.

Ожидаемый стартовый результат — в [STARTER-STATE.md](STARTER-STATE.md). Проверка из корня проекта: `python check.py lab04`.
