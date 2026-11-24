from django.test import TestCase
from django.urls import reverse

from .forms import StudentForm
from .models import Student


class StudentCrudTests(TestCase):
    def setUp(self):
        self.student = Student.objects.create(
            first_name="Awa",
            last_name="Diop",
            email="awa.diop@ecole.sn",
            classe="L1",
            phone="771234567",
        )

    def test_phone_validation_removes_spaces(self):
        form = StudentForm(
            data={
                "first_name": "Moussa",
                "last_name": "Sarr",
                "email": "moussa.sarr@ecole.sn",
                "classe": "L2",
                "phone": "77 123 45 67",
                "birth_date": "",
                "active": True,
            }
        )
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.save().phone, "771234567")

    def test_phone_validation_rejects_invalid_phone(self):
        form = StudentForm(
            data={
                "first_name": "Moussa",
                "last_name": "Sarr",
                "email": "moussa.sarr@ecole.sn",
                "classe": "L2",
                "phone": "77-12",
                "birth_date": "",
                "active": True,
            }
        )
        self.assertFalse(form.is_valid())
        self.assertIn("phone", form.errors)

    def test_update_keeps_same_student(self):
        response = self.client.post(
            reverse("students:update", args=[self.student.id]),
            {
                "first_name": "Awa",
                "last_name": "Diop",
                "email": "awa.diop@ecole.sn",
                "classe": "L3",
                "phone": "771234567",
                "birth_date": "",
                "active": True,
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Student.objects.count(), 1)
        self.student.refresh_from_db()
        self.assertEqual(self.student.classe, "L3")

    def test_delete_requires_post(self):
        response = self.client.get(
            reverse("students:delete", args=[self.student.id])
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Student.objects.filter(id=self.student.id).exists())

        response = self.client.post(
            reverse("students:delete", args=[self.student.id])
        )
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Student.objects.filter(id=self.student.id).exists())
