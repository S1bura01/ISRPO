"""Сериализаторы Django REST Framework для API доступа к данным."""
from rest_framework import serializers
from .models import AcademicGroup, Grade, Student


class AcademicGroupSerializer(serializers.ModelSerializer):
    class Meta:
        model = AcademicGroup
        fields = ["id", "code", "specialty", "course"]


class StudentSerializer(serializers.ModelSerializer):
    group_code = serializers.CharField(source="group.code", read_only=True)

    class Meta:
        model = Student
        fields = [
            "id",
            "group",
            "group_code",
            "last_name",
            "first_name",
            "patronymic",
            "gpa",
            "is_active",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def validate_gpa(self, value):
        if value < 2.0 or value > 5.0:
            raise serializers.ValidationError("Средний балл должен быть от 2.00 до 5.00")
        return value


class GradeSerializer(serializers.ModelSerializer):
    subject_title = serializers.CharField(source="subject.title", read_only=True)

    class Meta:
        model = Grade
        fields = ["id", "student", "subject", "subject_title", "score", "exam_date"]
