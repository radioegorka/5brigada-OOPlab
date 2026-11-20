# Исходные проверки ЛР3

Успешных проверок: **10**. Ожидаемых падений: **7**.

Не завершены общий интерфейс, алгоритмы исполнителей и основной метод сервиса. Поэтому один незаполненный метод может вызвать несколько падений — это не несколько независимых задач.

Падения ниже связаны с конкретными требованиями [TASK.md](TASK.md). После обязательной части все они должны пройти. Бонус проверяется отдельно и не входит в эти числа.

## Новые последовательности и конфигурации

- `tests.test_progression::test_progression_authorization_does_not_cache_denial`

## Предметный контракт и общий интерфейс

- `tests.test_contract::test_abc_is_abstract`
- `tests.test_contract::test_allow_and_decline`
- `tests.test_contract::test_first_and_priority_choose_different_real_failures`
- `tests.test_contract::test_requests_are_independent_and_not_mutated`
- `tests.test_review_contract::test_review_priority_uses_names_not_input_position`
- `tests.test_review_contract::test_review_service_uses_rule_in_lab3`

## Порядок проверки

Из корня проекта: `python check.py lab03`. Сначала прочитайте первый traceback и ожидаемый результат сценария. Не отключайте тесты, которые пока не проходят.

Ошибка импорта или установки не относится к заданию. Если исходный набор результатов отличается, сохраните вывод и сообщите преподавателю; не удаляйте решения и служебные файлы.
