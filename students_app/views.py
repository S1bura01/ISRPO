"""REST API и интеллектуальный веб-интерфейс (Django + DRF)."""
from django.db.models import Q
from django.shortcuts import render
from rest_framework import viewsets
from .models import AcademicGroup, Student, UserPreference
from .serializers import AcademicGroupSerializer, StudentSerializer


class AcademicGroupViewSet(viewsets.ModelViewSet):
    queryset = AcademicGroup.objects.all()
    serializer_class = AcademicGroupSerializer


class StudentViewSet(viewsets.ModelViewSet):
    """CRUD API (GET, POST, PUT, DELETE) с поиском, фильтрацией и сортировкой."""
    serializer_class = StudentSerializer

    def get_queryset(self):
        qs = Student.objects.select_related("group").all()
        q = self.request.query_params.get("q", "").strip()
        group = self.request.query_params.get("group", "").strip()
        min_gpa = self.request.query_params.get("min_gpa", "").strip()
        sort_by = self.request.query_params.get("sort", "-gpa")
        if q:
            qs = qs.filter(
                Q(last_name__icontains=q)
                | Q(first_name__icontains=q)
                | Q(patronymic__icontains=q)
            )
        if group:
            qs = qs.filter(group__code=group)
        if min_gpa:
            qs = qs.filter(gpa__gte=min_gpa)
        allowed_sorts = {"gpa", "-gpa", "last_name", "-last_name", "group__code"}
        if sort_by in allowed_sorts:
            qs = qs.order_by(sort_by, "last_name")
        return qs


def student_dashboard(request):
    """Интеллектуальный веб-интерфейс: таблица с поиском, сортировкой и адаптацией."""
    username = request.user.username if request.user.is_authenticated else "guest"
    pref, _ = UserPreference.objects.get_or_create(username=username)
    if "sort" in request.GET or "group" in request.GET or "min_gpa" in request.GET:
        pref.sort_by = request.GET.get("sort", pref.sort_by)
        pref.group_code = request.GET.get("group", "")
        pref.min_gpa = request.GET.get("min_gpa") or 2.0
        pref.save()
    q = request.GET.get("q", "").strip()
    students = Student.objects.select_related("group").filter(gpa__gte=pref.min_gpa)
    if pref.group_code:
        students = students.filter(group__code=pref.group_code)
    if q:
        students = students.filter(
            Q(last_name__icontains=q) | Q(first_name__icontains=q)
        )
    students = students.order_by(pref.sort_by, "last_name")
    groups = AcademicGroup.objects.all()
    total_count = Student.objects.count()
    return render(
        request,
        "students/index.html",
        {
            "students": students,
            "groups": groups,
            "pref": pref,
            "q": q,
            "total_count": total_count,
        },
    )
