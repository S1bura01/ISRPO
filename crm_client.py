"""crm_client.py — Модуль интеграции системы учёта студентов с CRM SimpleOne.
Вариант 5, Уровень 2 (продвинутый): REST API, логирование, защита от дубликатов."""
import json
import logging
import os
import sys
from typing import Any
import requests

logging.basicConfig(
    filename="crm_sync.log",
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    encoding="utf-8",
)


def load_config(path: str = "config.json") -> str:
    """Загружает URL вебхука/API CRM из защищённого файла конфигурации."""
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data["crm_webhook_url"].rstrip("/")


def call_crm_method(webhook_url: str, method: str, payload: dict[str, Any]) -> dict | None:
    """Отправляет POST-запрос к REST API CRM с обработкой сетевых ошибок."""
    url = f"{webhook_url}/{method}.json"
    try:
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
        result = response.json()
        logging.info(f"{method} OK result={result.get('result')}")
        return result
    except requests.exceptions.RequestException as err:
        logging.error(f"connection_failed method={method} err={err}")
        print(f"[Ошибка соединения с CRM]: {err}")
        return None


def find_contact_by_email(webhook_url: str, email: str) -> int | None:
    """Проверяет наличие контакта в CRM по email (защита от дубликатов)."""
    res = call_crm_method(webhook_url, "crm.contact.list", {"filter": {"EMAIL": email}})
    if not res:
        return None
    items = res.get("result") or []
    return items[0].get("ID") if isinstance(items, list) and items else None


def load_students_from_lr5() -> list[dict[str, Any]]:
    """Загружает записи студентов из ЛР №5 (Django ORM или эталонная выборка)."""
    try:
        os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
        import django
        django.setup()
        from students_app.models import Student
        records = []
        for st in Student.objects.select_related("group", "profile").all():
            email = getattr(getattr(st, "profile", None), "email", f"s{st.id}@edu.lgtu.ru")
            phone = getattr(getattr(st, "profile", None), "phone", "+7-900-000-00-00")
            records.append({
                "last_name": st.last_name, "first_name": st.first_name,
                "patronymic": st.patronymic, "group": st.group.code,
                "gpa": float(st.gpa), "email": email, "phone": phone,
            })
        if records:
            return records
    except Exception:
        pass
    return [
        {"last_name": "Жигулин", "first_name": "Егор", "patronymic": "Александрович",
         "group": "Т9-ИП-25-1", "gpa": 4.85, "email": "zhigulin@edu.lgtu.ru", "phone": "+7-900-111-22-33"},
        {"last_name": "Иванов", "first_name": "Иван", "patronymic": "Иванович",
         "group": "ИС-21", "gpa": 4.20, "email": "ivanov@edu.lgtu.ru", "phone": "+7-900-222-33-44"},
        {"last_name": "Петрова", "first_name": "Анна", "patronymic": "Сергеевна",
         "group": "ИС-21", "gpa": 4.90, "email": "petrova@edu.lgtu.ru", "phone": "+7-900-333-44-55"},
        {"last_name": "Сидоров", "first_name": "Пётр", "patronymic": "",
         "group": "ИС-22", "gpa": 3.60, "email": "sidorov@edu.lgtu.ru", "phone": "+7-900-444-55-66"},
        {"last_name": "Кузнецова", "first_name": "Мария", "patronymic": "Олеговна",
         "group": "ИС-22", "gpa": 4.90, "email": "kuznetsova@edu.lgtu.ru", "phone": "+7-900-555-66-77"},
    ]


def sync_student_to_crm(webhook_url: str, student: dict[str, Any]) -> str:
    """Создаёт карточку слушателя и заявку на обучение, избегая дубликатов."""
    existing_id = find_contact_by_email(webhook_url, student["email"])
    if existing_id is not None:
        logging.warning(f"duplicate_skipped email={student['email']} ID={existing_id}")
        return "duplicate"
    fio = f"{student['last_name']} {student['first_name']} {student['patronymic']}".strip()
    contact_res = call_crm_method(webhook_url, "crm.contact.add", {"fields": {
        "NAME": student["first_name"], "LAST_NAME": student["last_name"],
        "EMAIL": [{"VALUE": student["email"], "VALUE_TYPE": "WORK"}],
        "PHONE": [{"VALUE": student["phone"], "VALUE_TYPE": "WORK"}],
    }})
    if not contact_res:
        return "error"
    contact_id = contact_res.get("result")
    deal_res = call_crm_method(webhook_url, "crm.deal.add", {"fields": {
        "TITLE": f"Заявка на обучение: {fio} ({student['group']})",
        "COMMENTS": f"Средний балл (GPA): {student['gpa']:.2f}",
        "CURRENCY_ID": "RUB", "CONTACT_ID": contact_id,
    }})
    return "created" if deal_res else "error"


def main() -> None:
    webhook_url = "http://127.0.0.1:9999/" if "--test-error" in sys.argv else load_config()
    stats = {"created": 0, "duplicate": 0, "error": 0}
    for st in load_students_from_lr5():
        status = sync_student_to_crm(webhook_url, st)
        stats[status] += 1
    print(f"Итог: создано={stats['created']}, пропущено (дубли)={stats['duplicate']}, ошибок={stats['error']}")


if __name__ == "__main__":
    main()
