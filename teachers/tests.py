from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.test import TestCase
from django.urls import reverse

from .forms import TeacherForm
from .models import Teacher


class TeacherCrudTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(
            username="direction",
            password="secure-test-password",
        )
        user.user_permissions.set(
            Permission.objects.filter(
                content_type__app_label="teachers",
                codename__in=[
                    "view_teacher",
                    "add_teacher",
                    "change_teacher",
                    "delete_teacher",
                ],
            )
        )
        self.client.force_login(user)

    def test_create_teacher(self):
        response = self.client.post(
            reverse("teachers:create"),
            {
                "first_name": "Fatou",
                "last_name": "Ndiaye",
                "email": "fatou.ndiaye@isepat.edu.sn",
                "subject": "Django",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            Teacher.objects.filter(email="fatou.ndiaye@isepat.edu.sn").exists()
        )

    def test_teacher_email_must_use_school_domain(self):
        form = TeacherForm(
            data={
                "first_name": "Fatou",
                "last_name": "Ndiaye",
                "email": "fatou.ndiaye@ecole.sn",
                "subject": "Django",
            }
        )
        self.assertFalse(form.is_valid())
        self.assertIn("email", form.errors)

    def test_update_and_delete_teacher(self):
        teacher = Teacher.objects.create(
            first_name="Fatou",
            last_name="Ndiaye",
            email="fatou.ndiaye@isepat.edu.sn",
            subject="Django",
        )
        response = self.client.post(
            reverse("teachers:update", args=[teacher.id]),
            {
                "first_name": "Fatou",
                "last_name": "Ndiaye",
                "email": "fatou.ndiaye@isepat.edu.sn",
                "subject": "Python",
            },
        )
        self.assertEqual(response.status_code, 302)
        teacher.refresh_from_db()
        self.assertEqual(teacher.subject, "Python")

        response = self.client.get(
            reverse("teachers:delete", args=[teacher.id])
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Teacher.objects.filter(id=teacher.id).exists())

        response = self.client.post(
            reverse("teachers:delete", args=[teacher.id])
        )
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Teacher.objects.filter(id=teacher.id).exists())

    def test_change_permission_does_not_allow_teacher_deletion(self):
        editor = get_user_model().objects.create_user(
            username="enseignant",
            password="secure-test-password",
        )
        editor.user_permissions.set(
            Permission.objects.filter(
                content_type__app_label="teachers",
                codename__in=["view_teacher", "change_teacher"],
            )
        )
        self.client.force_login(editor)

        self.assertEqual(self.client.get(reverse("teachers:list")).status_code, 200)
        self.assertEqual(
            self.client.get(reverse("teachers:create")).status_code,
            403,
        )
        teacher = Teacher.objects.create(
            first_name="Fatou",
            last_name="Ndiaye",
            email="fatou.ndiaye@isepat.edu.sn",
            subject="Django",
        )
        self.assertEqual(
            self.client.get(
                reverse("teachers:update", args=[teacher.id])
            ).status_code,
            200,
        )
        self.assertEqual(
            self.client.get(
                reverse("teachers:delete", args=[teacher.id])
            ).status_code,
            403,
        )
