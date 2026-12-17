"""expert_system.py — Продукционная экспертная система для предметной области
«Учёт студентов» (Вариант 5, Уровень 2 — продвинутый).
Определение академического статуса студента и назначения стипендии
с механизмом прямого вывода, трассировкой объяснений и интеграцией с БД ЛР №5."""
import os
import sys
from typing import Any


def validate_facts(facts: dict[str, Any]) -> None:
    """Проверка корректности входных фактов рабочей памяти."""
    gpa = float(facts["gpa"])
    if not (2.0 <= gpa <= 5.0):
        raise ValueError("Средний балл (GPA) должен находиться в диапазоне от 2.00 до 5.00.")
    debts = int(facts["debts"])
    if debts < 0:
        raise ValueError("Количество академических задолженностей не может быть отрицательным.")
    min_score = int(facts["min_score"])
    if not (2 <= min_score <= 5):
        raise ValueError("Минимальная оценка за сессию должна быть от 2 до 5.")


def run_expert_system(facts: dict[str, Any]) -> tuple[dict[str, Any], list[str]]:
    """
    Механизм прямого вывода (forward chaining).
    Принимает рабочую память (словарь facts).
    Возвращает итоговое решение (словарь result) и список сработавших правил (applied_rules).
    """
    validate_facts(facts)
    wm = dict(facts)
    applied_rules: list[str] = []

    if not wm["is_active"]:
        wm["status"] = "Отчислен / академический отпуск"
        wm["scholarship"] = "Стипендия не назначается (0 руб.)"
        applied_rules.append(
            "R1: is_active == False -> статус «Отчислен / академический отпуск», "
            "стипендия не назначается"
        )
        return {
            "status": wm["status"],
            "scholarship": wm["scholarship"],
            "recommendation": "Выплата стипендии прекращена; требуется проверка приказа в деканате.",
        }, applied_rules

    if wm["debts"] > 0 or wm["min_score"] == 2:
        wm["has_debt"] = True
        applied_rules.append(
            f"R2: debts={wm['debts']} > 0 ИЛИ min_score={wm['min_score']} == 2 -> "
            "установлен промежуточный факт has_debt=True"
        )
    else:
        wm["has_debt"] = False
        applied_rules.append(
            f"R3: debts={wm['debts']} == 0 И min_score={wm['min_score']} > 2 -> "
            "установлен промежуточный факт has_debt=False (сессия сдана без двоек)"
        )

    if wm["has_debt"]:
        wm["status"] = "Должник"
        wm["scholarship"] = "Стипендия не назначается (0 руб.)"
        applied_rules.append(
            "R4: has_debt == True -> статус «Должник», академическая стипендия не назначается"
        )
        recommendation = (
            "Назначить график пересдач и уведомить куратора группы."
            if wm["debts"] <= 2
            else "Критический уровень задолженностей: подготовить представление на комиссию."
        )
        if wm["debts"] > 2:
            applied_rules.append(
                f"R5: has_debt == True И debts={wm['debts']} > 2 -> "
                "рекомендация: представление на отчисление / комиссию"
            )
        return {
            "status": wm["status"],
            "scholarship": wm["scholarship"],
            "recommendation": recommendation,
        }, applied_rules

    if wm["min_score"] == 5 and wm["gpa"] >= 4.75:
        wm["status"] = "Отличник"
        applied_rules.append(
            f"R6: has_debt == False И min_score=5 И gpa={wm['gpa']:.2f} >= 4.75 -> "
            "статус «Отличник»"
        )
    elif wm["min_score"] >= 4 and wm["gpa"] >= 4.00:
        wm["status"] = "Хорошист"
        applied_rules.append(
            f"R7: has_debt == False И min_score={wm['min_score']} >= 4 И "
            f"gpa={wm['gpa']:.2f} >= 4.00 -> статус «Хорошист»"
        )
    else:
        wm["status"] = "Успевающий (с оценками «удовлетворительно»)"
        applied_rules.append(
            f"R8: has_debt == False И (min_score={wm['min_score']} == 3 ИЛИ "
            f"gpa={wm['gpa']:.2f} < 4.00) -> статус «Успевающий (с оценками 3)»"
        )

    if wm["status"] == "Отличник":
        if wm["has_achievements"]:
            wm["scholarship"] = "Повышенная государственная академическая стипендия (ПГАС — 100% + надбавка)"
            applied_rules.append(
                "R9: status == «Отличник» И has_achievements == True -> "
                "назначена повышенная стипендия (ПГАС)"
            )
        else:
            wm["scholarship"] = "Повышенная академическая стипендия за отличную учёбу (+50%)"
            applied_rules.append(
                "R10: status == «Отличник» И has_achievements == False -> "
                "назначена академическая стипендия отличника (+50%)"
            )
        recommendation = "Рекомендовать к участию в конкурсах на именные стипендии и научную работу."
    elif wm["status"] == "Хорошист":
        wm["scholarship"] = "Базовая государственная академическая стипендия (100%)"
        applied_rules.append(
            "R11: status == «Хорошист» -> назначена базовая академическая стипендия"
        )
        recommendation = "Стипендия назначена на текущий семестр; поддерживать средний балл >= 4.00."
    else:
        wm["scholarship"] = "Академическая стипендия не назначается (0 руб.)"
        applied_rules.append(
            "R12: status == «Успевающий (с оценками 3)» -> академическая стипендия не назначается"
        )
        recommendation = "Допущен к обучению без задолженностей; для получения стипендии закрыть сессию без «3»."

    return {
        "status": wm["status"],
        "scholarship": wm["scholarship"],
        "recommendation": recommendation,
    }, applied_rules


def load_students_from_lr5_db() -> list[dict[str, Any]]:
    """Загружает записи студентов из БД ЛР №5 (Django ORM) или эталонную выборку."""
    try:
        os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
        import django
        django.setup()
        from students_app.models import Student
        records = []
        for st in Student.objects.select_related("group").prefetch_related("grades").all():
            scores = [g.score for g in st.grades.all()]
            min_score = min(scores) if scores else (5 if float(st.gpa) >= 4.75 else (4 if float(st.gpa) >= 4.0 else 3))
            debts = sum(1 for s in scores if s == 2)
            records.append({
                "fio": f"{st.last_name} {st.first_name} {st.patronymic}".strip(),
                "group": st.group.code,
                "gpa": float(st.gpa),
                "min_score": min_score,
                "debts": debts,
                "is_active": st.is_active,
                "has_achievements": float(st.gpa) >= 4.85,
            })
        if records:
            return records
    except Exception:
        pass
    return [
        {"fio": "Жигулин Егор Александрович", "group": "Т9-ИП-25-1", "gpa": 4.85, "min_score": 5, "debts": 0, "is_active": True, "has_achievements": True},
        {"fio": "Иванов Иван Иванович", "group": "ИС-21", "gpa": 4.20, "min_score": 4, "debts": 0, "is_active": True, "has_achievements": False},
        {"fio": "Петрова Анна Сергеевна", "group": "ИС-21", "gpa": 4.90, "min_score": 5, "debts": 0, "is_active": True, "has_achievements": False},
        {"fio": "Сидоров Пётр", "group": "ИС-22", "gpa": 3.60, "min_score": 3, "debts": 0, "is_active": True, "has_achievements": False},
        {"fio": "Кузнецова Мария Олеговна", "group": "ИС-22", "gpa": 4.90, "min_score": 5, "debts": 0, "is_active": True, "has_achievements": True},
    ]


def print_report(title: str, facts: dict[str, Any], result: dict[str, Any], rules: list[str]) -> None:
    print(f"\n=== {title} ===")
    print(f"Статус студента : {result['status']}")
    print(f"Стипендия       : {result['scholarship']}")
    print(f"Рекомендация    : {result['recommendation']}")
    print("Объяснение вывода (цепочка сработавших правил):")
    for step in rules:
        print(f"  * {step}")


def main() -> None:
    if "--demo-lr5" in sys.argv:
        for student in load_students_from_lr5_db():
            res, exp = run_expert_system(student)
            print_report(f"{student['fio']} ({student['group']})", student, res, exp)
        return
    print("=== Экспертная система: Учёт студентов и стипендий (Вариант 5) ===")
    try:
        current_facts = {
            "gpa": float(input("Средний балл студента (2.00–5.00): ")),
            "min_score": int(input("Минимальная оценка за последнюю сессию (2–5): ")),
            "debts": int(input("Количество академических задолженностей (0+): ")),
            "is_active": input("Студент активен (обучается)? (y/n): ").strip().lower() in ("y", "yes", "д", "да", "1"),
            "has_achievements": input("Есть научные/общественные достижения? (y/n): ").strip().lower() in ("y", "yes", "д", "да", "1"),
        }
        result, explanation = run_expert_system(current_facts)
        print_report("Результат анализа (ручной ввод)", current_facts, result, explanation)
    except ValueError as err:
        print(f"Ошибка ввода данных: {err}")


if __name__ == "__main__":
    main()
