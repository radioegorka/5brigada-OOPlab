# Исходные проверки ЛР5

Успешных проверок: **13**. Ожидаемых падений: **9**.

Не завершены использование переданных зависимостей, сборка и основной путь операции. Проверки вызывают разные конфигурации и ошибающегося исполнителя; ошибка не должна превращаться в успешный результат или повторную операцию.

Падения ниже связаны с конкретными требованиями [TASK.md](TASK.md). После обязательной части все они должны пройти. Бонус проверяется отдельно и не входит в эти числа.

## Новые последовательности и конфигурации

- `tests.test_progression::test_progression_authorization_does_not_cache_denial`
- `tests.test_progression::test_progression_extra_lab05`
- `tests.test_progression::test_progression_false_dependency_is_not_replaced`

## Предметный контракт и общий интерфейс

- `tests.test_contract::test_allow_and_decline`
- `tests.test_contract::test_injected_policy_is_used`
- `tests.test_contract::test_invalid_approval_or_invented_reason_is_rejected`
- `tests.test_contract::test_policy_failure_is_not_approval`
- `tests.test_contract::test_requests_are_independent_and_not_mutated`
- `tests.test_review_contract::test_review_valid_control_policy_called_once`

## Порядок проверки

Из корня проекта: `python check.py lab05`. Сначала прочитайте первый traceback и ожидаемый результат сценария. Не отключайте тесты, которые пока не проходят.

Ошибка импорта или установки не относится к заданию. Если исходный набор результатов отличается, сохраните вывод и сообщите преподавателю; не удаляйте решения и служебные файлы.
