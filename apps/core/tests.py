from datetime import time, timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from apps.appointments.models import Appointment
from apps.core.models import ContactMessage
from apps.services.models import Service, ServiceCategory
from apps.staff.models import StaffMember

User = get_user_model()


class StudioFlowSmokeAndAccessTests(TestCase):
    """End-to-end tests for public routes, forms, bookings, auth, and permissions."""

    def setUp(self):
        self.category = ServiceCategory.objects.create(
            name="Haircuts & Styling",
            description="Precision cuts and styling.",
            display_order=1,
            is_active=True,
        )
        self.service = Service.objects.create(
            category=self.category,
            name="Signature Haircut",
            description="A tailored haircut with wash and blowout finish.",
            price=Decimal("65.00"),
            duration_minutes=60,
            is_featured=True,
            is_popular=True,
            is_active=True,
        )
        self.staff_member = StaffMember.objects.create(
            name="Alex Rivera",
            role="Lead Stylist",
            experience_years=8,
            specializations="Precision Cuts, Blowouts",
            bio="Experienced stylist focused on natural movement.",
            is_featured=True,
            is_active=True,
        )
        self.staff_member.services.add(self.service)

        self.customer = User.objects.create_user(
            username="customer1",
            email="customer1@example.com",
            password="StrongPassword123!",
            first_name="Jamie",
            last_name="Lee",
        )
        self.manager = User.objects.create_user(
            username="manager1",
            email="manager1@example.com",
            password="StrongPassword123!",
            first_name="Taylor",
            last_name="Morgan",
            is_staff=True,
        )

    def test_public_pages_load(self):
        urls = [
            reverse("core:home"),
            reverse("core:about"),
            reverse("core:contact"),
            reverse("services:list"),
            reverse("services:detail", kwargs={"slug": self.service.slug}),
            reverse("staff:list"),
            reverse("staff:detail", kwargs={"slug": self.staff_member.slug}),
            reverse("appointments:create"),
            reverse("accounts:login"),
            reverse("accounts:register"),
        ]
        for url in urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)

    def test_unknown_route_returns_404(self):
        response = self.client.get("/this-page-does-not-exist/")
        self.assertEqual(response.status_code, 404)

    def test_contact_form_valid_and_invalid(self):
        bad_resp = self.client.post(
            reverse("core:contact"),
            {"name": "A", "email": "not-an-email", "subject": "Hi", "message": "Short"},
        )
        self.assertEqual(bad_resp.status_code, 200)
        self.assertEqual(ContactMessage.objects.count(), 0)

        good_resp = self.client.post(
            reverse("core:contact"),
            {
                "name": "Jordan Patel",
                "email": "jordan@example.com",
                "subject": "Service Question",
                "message": "Hello, do you offer consultations prior to color appointments?",
            },
            follow=True,
        )
        self.assertEqual(good_resp.status_code, 200)
        self.assertEqual(ContactMessage.objects.count(), 1)
        self.assertEqual(ContactMessage.objects.first().name, "Jordan Patel")

    def test_appointment_creation_and_past_date_validation(self):
        yesterday = timezone.localdate() - timedelta(days=1)
        tomorrow = timezone.localdate() + timedelta(days=1)

        invalid_resp = self.client.post(
            reverse("appointments:create"),
            {
                "service": self.service.pk,
                "preferred_staff": self.staff_member.pk,
                "preferred_date": yesterday.isoformat(),
                "preferred_time": time(11, 0).strftime("%H:%M"),
                "full_name": "Guest Client",
                "email": "guest@example.com",
                "phone": "+1 555 222 3333",
            },
        )
        self.assertEqual(invalid_resp.status_code, 200)
        self.assertEqual(Appointment.objects.count(), 0)

        valid_resp = self.client.post(
            reverse("appointments:create"),
            {
                "service": self.service.pk,
                "preferred_staff": self.staff_member.pk,
                "preferred_date": tomorrow.isoformat(),
                "preferred_time": time(11, 0).strftime("%H:%M"),
                "full_name": "Guest Client",
                "email": "guest@example.com",
                "phone": "+1 555 222 3333",
            },
            follow=True,
        )
        self.assertEqual(valid_resp.status_code, 200)
        self.assertEqual(Appointment.objects.count(), 1)
        appt = Appointment.objects.first()
        self.assertContains(valid_resp, appt.reference_code)

        # A different anonymous session cannot inspect another guest's confirmation page
        other_client = self.client_class()
        denied = other_client.get(
            reverse("appointments:success", kwargs={"reference_code": appt.reference_code})
        )
        self.assertEqual(denied.status_code, 403)

    def test_customer_profile_auto_created(self):
        self.assertTrue(hasattr(self.customer, "customer_profile"))

    def test_dashboard_permissions(self):
        dashboard_url = reverse("dashboard:index")

        # Anonymous redirected to login
        anon_resp = self.client.get(dashboard_url)
        self.assertEqual(anon_resp.status_code, 302)
        self.assertIn(reverse("accounts:login"), anon_resp.url)

        # Regular customer receives 403 Forbidden
        self.client.force_login(self.customer)
        cust_resp = self.client.get(dashboard_url)
        self.assertEqual(cust_resp.status_code, 403)

        # Staff user can access dashboard
        self.client.force_login(self.manager)
        staff_resp = self.client.get(dashboard_url)
        self.assertEqual(staff_resp.status_code, 200)

        # Regular customer cannot access Django admin
        self.client.force_login(self.customer)
        admin_resp = self.client.get("/admin/", follow=False)
        self.assertEqual(admin_resp.status_code, 302)
        self.assertIn("/admin/login/", admin_resp.url)
