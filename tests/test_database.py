import unittest
from django.test import TestCase
from students_app.models import AcademicGroup, Grade, Student, StudentProfile, Subject, UserPreference


class TestDatabaseStorage(TestCase):
    def setUp(self):
        self.grp = AcademicGroup.objects.create(
            code="Т9-ИП-25-1", specialty="ИСиП", course=2
        )
        self.st = Student.objects.create(
            group=self.grp, last_name="Жигулин", first_name="Егор", patronymic="Александрович", gpa=4.85
        )

    def test_crud_student_and_join_query(self):
        StudentProfile.objects.create(student=self.st, email="egor@edu.lgtu.ru", phone="+79001112233")
        fetched = Student.objects.select_related("group", "profile").get(pk=self.st.pk)
        self.assertEqual(fetched.group.code, "Т9-ИП-25-1")
        self.assertEqual(fetched.profile.email, "egor@edu.lgtu.ru")
        fetched.gpa = 4.90
        fetched.save()
        self.assertEqual(float(Student.objects.get(pk=self.st.pk).gpa), 4.90)
        fetched.delete()
        self.assertFalse(StudentProfile.objects.filter(pk=self.st.pk).exists())

    def test_many_to_many_grades_and_user_preferences(self):
        subj = Subject.objects.create(title="ИС разработки ПО", hours=144)
        Grade.objects.create(student=self.st, subject=subj, score=5, exam_date="2026-06-15")
        self.assertEqual(self.st.grades.count(), 1)
        pref = UserPreference.objects.create(username="egor", min_gpa=4.50)
        self.assertEqual(float(pref.min_gpa), 4.50)
