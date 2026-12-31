from datetime import timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.services.models import Service, ServiceCategory
from apps.staff.models import StaffMember


class Command(BaseCommand):
    help = "Seed sample salon categories, services, and staff profiles (idempotent)."

    def handle(self, *args, **options):
        categories_data = [
            {
                "name": "Haircuts & Styling",
                "description": "Tailored cuts, blowouts, and occasion styling shaped around your natural texture.",
                "display_order": 1,
            },
            {
                "name": "Color & Dimensional Care",
                "description": "Thoughtful custom color services formulated for luminosity and hair health.",
                "display_order": 2,
            },
            {
                "name": "Barber & Grooming",
                "description": "Clean precision cuts, fades, and traditional beard shaping with calm attention to detail.",
                "display_order": 3,
            },
            {
                "name": "Scalp & Spa Rituals",
                "description": "Restorative treatments designed to nourish the scalp, revive shine, and help you unwind.",
                "display_order": 4,
            },
        ]

        categories = {}
        for item in categories_data:
            cat, _ = ServiceCategory.objects.update_or_create(
                name=item["name"],
                defaults={
                    "description": item["description"],
                    "display_order": item["display_order"],
                    "is_active": True,
                },
            )
            categories[cat.name] = cat

        services_data = [
            {
                "category": "Haircuts & Styling",
                "name": "Signature Haircut & Blowout",
                "short_description": "Personalized consultation, relaxing cleanse, tailored cut, and polished blowout finish.",
                "description": (
                    "Every visit begins with a focused consultation to match shape, movement, and everyday "
                    "maintenance to your lifestyle. Includes a gentle scalp wash, precision cut, and round-brush finish."
                ),
                "price": Decimal("68.00"),
                "duration_minutes": 60,
                "fallback_image": "images/service-hair.svg",
                "is_featured": True,
                "is_popular": True,
            },
            {
                "category": "Haircuts & Styling",
                "name": "Silk Blowout & Finish",
                "short_description": "Smooth volume or soft waves crafted for events, meetings, or a fresh weekly reset.",
                "description": (
                    "An energizing wash followed by heat-protective styling tailored to your desired finish—"
                    "sleek and glossy, bouncy volume, or relaxed modern waves."
                ),
                "price": Decimal("48.00"),
                "duration_minutes": 45,
                "fallback_image": "images/service-hair.svg",
                "is_featured": False,
                "is_popular": True,
            },
            {
                "category": "Color & Dimensional Care",
                "name": "Lived-In Balayage",
                "short_description": "Hand-painted ribbons of light for effortless dimension and graceful grow-out.",
                "description": (
                    "Custom hand-painted lightening designed to mimic natural sun-kissed tones, paired with a "
                    "demi-permanent gloss toner and bond-supporting conditioning treatment."
                ),
                "price": Decimal("185.00"),
                "duration_minutes": 150,
                "fallback_image": "images/service-color.svg",
                "is_featured": True,
                "is_popular": True,
            },
            {
                "category": "Color & Dimensional Care",
                "name": "Single-Process Gloss & Color",
                "short_description": "Seamless root-to-end color refresh with luminous mirror shine.",
                "description": (
                    "Ideal for grey coverage or enriching your natural shade with balanced tone and softness. "
                    "Includes a protective rinse and blow-dry finish."
                ),
                "price": Decimal("110.00"),
                "duration_minutes": 90,
                "fallback_image": "images/service-color.svg",
                "is_featured": True,
                "is_popular": False,
            },
            {
                "category": "Barber & Grooming",
                "name": "Classic Barber Cut & Finish",
                "short_description": "Tailored scissor or clipper cut with crisp neckline detailing and style finish.",
                "description": (
                    "Clean, structured barbering crafted to grow out effortlessly. Includes hot towel neck finish, "
                    "light scalp massage, and styling guidance."
                ),
                "price": Decimal("45.00"),
                "duration_minutes": 45,
                "fallback_image": "images/service-grooming.svg",
                "is_featured": True,
                "is_popular": True,
            },
            {
                "category": "Barber & Grooming",
                "name": "Hot Towel Beard Sculpt",
                "short_description": "Balanced beard shaping, aromatic steam towels, and conditioning beard oil.",
                "description": (
                    "Precision trimming and cheek-line detailing complemented by soothing warm towels and a "
                    "lightweight botanical balm finish."
                ),
                "price": Decimal("32.00"),
                "duration_minutes": 30,
                "fallback_image": "images/service-grooming.svg",
                "is_featured": False,
                "is_popular": True,
            },
            {
                "category": "Scalp & Spa Rituals",
                "name": "Botanical Scalp Detox Ritual",
                "short_description": "Exfoliating scalp care, slow tension-release massage, and deep hydration mask.",
                "description": (
                    "Clears product buildup and refreshes the scalp with gentle botanical exfoliation, steam infusion, "
                    "and restorative hair mask therapy."
                ),
                "price": Decimal("75.00"),
                "duration_minutes": 60,
                "fallback_image": "images/service-spa.svg",
                "is_featured": True,
                "is_popular": True,
            },
            {
                "category": "Scalp & Spa Rituals",
                "name": "Bond Repair Gloss Treatment",
                "short_description": "Intensive moisture and protein balance to smooth frizz and restore elasticity.",
                "description": (
                    "A targeted stand-alone or add-on treatment for dry, color-treated, or heat-stressed hair "
                    "leaving strands noticeably softer and easier to style."
                ),
                "price": Decimal("58.00"),
                "duration_minutes": 40,
                "fallback_image": "images/service-spa.svg",
                "is_featured": True,
                "is_popular": False,
            },
        ]

        created_services = {}
        for item in services_data:
            svc, _ = Service.objects.update_or_create(
                name=item["name"],
                defaults={
                    "category": categories[item["category"]],
                    "short_description": item["short_description"],
                    "description": item["description"],
                    "price": item["price"],
                    "duration_minutes": item["duration_minutes"],
                    "fallback_image": item["fallback_image"],
                    "is_featured": item["is_featured"],
                    "is_popular": item["is_popular"],
                    "is_active": True,
                },
            )
            created_services[svc.name] = svc

        staff_data = [
            {
                "name": "Sample Stylist One",
                "role": "Lead Hair Stylist",
                "experience_years": 9,
                "experience_summary": "Specializes in structured cuts, effortless movement, and editorial blowouts.",
                "specializations": "Precision Cuts, Blowouts, Texture Shaping",
                "bio": (
                    "Replace this placeholder biography with your lead stylist's real background, training, "
                    "and styling philosophy using the Django admin or StudioFlow Dashboard."
                ),
                "email": "stylist1@studioflow.example",
                "service_names": [
                    "Signature Haircut & Blowout",
                    "Silk Blowout & Finish",
                    "Bond Repair Gloss Treatment",
                ],
                "display_order": 1,
            },
            {
                "name": "Sample Stylist Two",
                "role": "Senior Color Specialist",
                "experience_years": 8,
                "experience_summary": "Focused on dimensional lived-in color and restorative gloss toning.",
                "specializations": "Balayage, Custom Gloss, Color Correction",
                "bio": (
                    "Replace this placeholder biography with your color specialist's real credentials and "
                    "approach to low-maintenance color from the dashboard."
                ),
                "email": "stylist2@studioflow.example",
                "service_names": [
                    "Lived-In Balayage",
                    "Single-Process Gloss & Color",
                    "Bond Repair Gloss Treatment",
                ],
                "display_order": 2,
            },
            {
                "name": "Sample Barber Three",
                "role": "Master Barber",
                "experience_years": 7,
                "experience_summary": "Known for tailored fades, classic scissor cuts, and calm grooming rituals.",
                "specializations": "Classic Cuts, Skin Fades, Beard Sculpting",
                "bio": (
                    "Replace this placeholder biography with your barber's real experience and specialty services "
                    "through the StudioFlow Dashboard or Django Admin."
                ),
                "email": "barber3@studioflow.example",
                "service_names": [
                    "Classic Barber Cut & Finish",
                    "Hot Towel Beard Sculpt",
                ],
                "display_order": 3,
            },
            {
                "name": "Sample Therapist Four",
                "role": "Scalp & Spa Specialist",
                "experience_years": 6,
                "experience_summary": "Dedicated to holistic scalp health, steam rituals, and calming guest care.",
                "specializations": "Scalp Detox, Botanical Spa, Deep Conditioning",
                "bio": (
                    "Replace this placeholder biography with your spa specialist's real certifications and "
                    "treatment philosophy through the dashboard."
                ),
                "email": "spa4@studioflow.example",
                "service_names": [
                    "Botanical Scalp Detox Ritual",
                    "Bond Repair Gloss Treatment",
                    "Silk Blowout & Finish",
                ],
                "display_order": 4,
            },
        ]

        for item in staff_data:
            member, _ = StaffMember.objects.update_or_create(
                name=item["name"],
                defaults={
                    "role": item["role"],
                    "experience_years": item["experience_years"],
                    "experience_summary": item["experience_summary"],
                    "specializations": item["specializations"],
                    "bio": item["bio"],
                    "email": item["email"],
                    "is_featured": True,
                    "is_active": True,
                    "display_order": item["display_order"],
                },
            )
            member.services.set(
                [created_services[n] for n in item["service_names"] if n in created_services]
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded {len(categories)} categories, {len(created_services)} services, "
                f"and {len(staff_data)} sample staff profiles (date: {timezone.localdate() + timedelta(days=0)})."
            )
        )
