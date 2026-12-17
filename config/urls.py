from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter
from students_app.views import AcademicGroupViewSet, StudentViewSet, student_dashboard

router = DefaultRouter()
router.register(r"students", StudentViewSet, basename="student")
router.register(r"groups", AcademicGroupViewSet, basename="group")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", student_dashboard, name="dashboard"),
    path("api/", include(router.urls)),
]
