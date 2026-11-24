from django.test import TestCase
from django.urls import reverse

from .models import Teacher


class TeacherCrudTests(TestCase):
    def test_create_teacher(self):
        response = self.client.post(
            reverse("teachers:create"),
            {
                "first_name": "Fatou",
                "last_name": "Ndiaye",
                "email": "fatou.ndiaye@ecole.sn",
                "subject": "Django",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            Teacher.objects.filter(email="fatou.ndiaye@ecole.sn").exists()
        )
