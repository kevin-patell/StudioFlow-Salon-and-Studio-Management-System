from django.urls import path

from . import views

app_name = "appointments"

urlpatterns = [
    path("book/", views.appointment_create, name="create"),
    path("my/", views.my_appointments, name="my_list"),
    path("confirmation/<str:reference_code>/", views.appointment_success, name="success"),
    path("<str:reference_code>/cancel/", views.cancel_appointment, name="cancel"),
]
