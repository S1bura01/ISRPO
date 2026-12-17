# Система учёта студентов — сквозной проект (ЛР №5, №6, №7)

**Студент:** Жигулин Егор Александрович (Т9-ИП-25-1)  
**Вариант:** 5 («Учёт студентов»)  
**Уровень сложности:** 2 (продвинутый)

## Состав проекта

* **ЛР №5:** схема БД PostgreSQL (`sql/schema_postgres.sql`), модели Django ORM (`students_app/models.py`), REST API (`students_app/serializers.py`, `students_app/views.py`), веб-интерфейс (`students_app/templates/students/index.html`), тесты БД (`tests/test_database.py`), документация `docs/database.md`.
* **ЛР №6:** продукционная экспертная система (`expert_system.py`) с прямым выводом, цепочкой объяснений и интеграцией с данными студентов ЛР №5; документация `docs/expert_system.md`.
* **ЛР №7:** интеграционный модуль с CRM SimpleOne через REST API (`crm_client.py`), эмулятор CRM (`crm_mock_server.py`), пример конфигурации `config.example.json`, логирование в `crm_sync.log`, защита от дубликатов; документация `docs/crm_integration.md`.
