from django.urls import path

from . import views

app_name = "dashboard"

urlpatterns = [
    path("", views.index, name="index"),
    path("appointments/", views.appointments_manage, name="appointments"),
    path(
        "appointments/<int:pk>/status/",
        views.appointment_update_status,
        name="appointment_status",
    ),
    path("services/", views.services_manage, name="services"),
    path("services/new/", views.service_create, name="service_create"),
    path("services/<int:pk>/edit/", views.service_edit, name="service_edit"),
    path("services/<int:pk>/toggle/", views.service_toggle, name="service_toggle"),
    path("staff/", views.staff_manage, name="staff"),
    path("staff/new/", views.staff_create, name="staff_create"),
    path("staff/<int:pk>/edit/", views.staff_edit, name="staff_edit"),
    path("staff/<int:pk>/toggle/", views.staff_toggle, name="staff_toggle"),
    path("customers/", views.customers_manage, name="customers"),
    path("messages/", views.messages_manage, name="messages"),
    path("messages/<int:pk>/toggle/", views.message_toggle_read, name="message_toggle"),
    path("messages/<int:pk>/delete/", views.message_delete, name="message_delete"),
]
