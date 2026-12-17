"""ORM-модели системы учёта студентов (Django ORM + PostgreSQL/SQLite)."""
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class AcademicGroup(models.Model):
    code = models.CharField("Шифр группы", max_length=20, unique=True)
    specialty = models.CharField("Специальность", max_length=120)
    course = models.PositiveSmallIntegerField(
        "Курс", validators=[MinValueValidator(1), MaxValueValidator(6)]
    )

    class Meta:
        db_table = "academic_groups"
        ordering = ["code"]

    def __str__(self):
        return self.code


class Student(models.Model):
    group = models.ForeignKey(
        AcademicGroup, on_delete=models.PROTECT, related_name="students"
    )
    last_name = models.CharField("Фамилия", max_length=50)
    first_name = models.CharField("Имя", max_length=50)
    patronymic = models.CharField("Отчество", max_length=50, blank=True, default="")
    gpa = models.DecimalField(
        "Средний балл",
        max_digits=3,
        decimal_places=2,
        validators=[MinValueValidator(2.0), MaxValueValidator(5.0)],
    )
    is_active = models.BooleanField("Активен", default=True)
    created_at = models.DateTimeField("Дата зачисления", auto_now_add=True)

    class Meta:
        db_table = "students"
        ordering = ["-gpa", "last_name", "first_name"]

    def __str__(self):
        return f"{self.last_name} {self.first_name} ({self.group.code})"


class StudentProfile(models.Model):
    student = models.OneToOneField(
        Student, on_delete=models.CASCADE, primary_key=True, related_name="profile"
    )
    email = models.EmailField("Электронная почта", max_length=100, unique=True)
    phone = models.CharField("Телефон", max_length=20, blank=True, default="")
    notes = models.TextField("Примечание", blank=True, default="")

    class Meta:
        db_table = "student_profiles"


class Subject(models.Model):
    title = models.CharField("Дисциплина", max_length=100, unique=True)
    hours = models.PositiveIntegerField("Часы", validators=[MinValueValidator(1)])

    class Meta:
        db_table = "subjects"
        ordering = ["title"]


class Grade(models.Model):
    student = models.ForeignKey(
        Student, on_delete=models.CASCADE, related_name="grades"
    )
    subject = models.ForeignKey(
        Subject, on_delete=models.PROTECT, related_name="grades"
    )
    score = models.PositiveSmallIntegerField(
        "Оценка", validators=[MinValueValidator(2), MaxValueValidator(5)]
    )
    exam_date = models.DateField("Дата экзамена")

    class Meta:
        db_table = "grades"
        unique_together = ("student", "subject")


class UserPreference(models.Model):
    username = models.CharField("Пользователь", max_length=50, unique=True)
    sort_by = models.CharField("Сортировка", max_length=30, default="-gpa")
    group_code = models.CharField("Фильтр группы", max_length=20, blank=True, default="")
    min_gpa = models.DecimalField("Мин. балл", max_digits=3, decimal_places=2, default=2.0)
    page_size = models.PositiveSmallIntegerField("Записей на странице", default=10)

    class Meta:
        db_table = "user_preferences"
