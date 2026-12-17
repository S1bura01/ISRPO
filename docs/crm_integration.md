# Документация по интеграции с CRM SimpleOne (ЛР №7, Вариант 5, Уровень 2)

* Конфигурация берется из `config.json` (шаблон: `config.example.json`).
* Модуль `crm_client.py` считывает студентов из БД ЛР №5, проверяет дубликаты по `EMAIL` через `crm.contact.list`, создаёт контакт (`crm.contact.add`) и заявку (`crm.deal.add`), пишет логи в `crm_sync.log`.
