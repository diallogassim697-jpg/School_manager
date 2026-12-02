from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.test import TestCase
from django.urls import reverse

from .forms import StudentForm
from .models import Student


class StudentCrudTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(
            username="direction",
            password="secure-test-password",
        )
        user.user_permissions.set(
            Permission.objects.filter(
                content_type__app_label="students",
                codename__in=[
                    "view_student",
                    "add_student",
                    "change_student",
                    "delete_student",
                ],
            )
        )
        self.client.force_login(user)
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

    def test_duplicate_email_is_rejected(self):
        form = StudentForm(
            data={
                "first_name": "Moussa",
                "last_name": "Sarr",
                "email": self.student.email,
                "classe": "L2",
                "phone": "",
                "birth_date": "",
                "active": True,
            }
        )
        self.assertFalse(form.is_valid())
        self.assertIn("email", form.errors)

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


class StudentAccessTests(TestCase):
    def setUp(self):
        self.student = Student.objects.create(
            first_name="Awa",
            last_name="Diop",
            email="awa.diop@ecole.sn",
            classe="L1",
        )

    def test_anonymous_student_access_redirects_to_login(self):
        response = self.client.get(reverse("students:list"))
        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={reverse('students:list')}",
        )
        self.assertRedirects(
            self.client.get(reverse("pages:home")),
            f"{reverse('accounts:login')}?next={reverse('pages:home')}",
        )
        self.assertEqual(self.client.get(reverse("pages:about")).status_code, 200)

    def test_view_permission_does_not_allow_student_creation(self):
        viewer = get_user_model().objects.create_user(
            username="consultation",
            password="secure-test-password",
        )
        viewer.user_permissions.add(
            Permission.objects.get(
                content_type__app_label="students",
                codename="view_student",
            )
        )
        self.client.force_login(viewer)

        self.assertEqual(
            self.client.get(reverse("students:list")).status_code,
            200,
        )
        self.assertEqual(
            self.client.get(reverse("students:create")).status_code,
            403,
        )
        self.assertContains(
            self.client.get(reverse("students:detail", args=[self.student.id])),
            "Awa Diop",
        )

    def test_change_permission_does_not_allow_student_deletion(self):
        editor = get_user_model().objects.create_user(
            username="enseignant",
            password="secure-test-password",
        )
        editor.user_permissions.set(
            Permission.objects.filter(
                content_type__app_label="students",
                codename__in=["view_student", "change_student"],
            )
        )
        self.client.force_login(editor)
        self.assertEqual(
            self.client.get(
                reverse("students:update", args=[self.student.id])
            ).status_code,
            200,
        )
        self.assertEqual(
            self.client.get(
                reverse("students:delete", args=[self.student.id])
            ).status_code,
            403,
        )

    def test_login_errors_and_logout_requires_post(self):
        get_user_model().objects.create_user(
            username="enseignant",
            password="correct-password",
        )
        response = self.client.post(
            reverse("accounts:login"),
            {"username": "enseignant", "password": "wrong-password"},
        )
        self.assertContains(response, "Identifiants incorrects.")

        response = self.client.post(
            reverse("accounts:login"),
            {"username": "enseignant", "password": "correct-password"},
        )
        self.assertRedirects(response, reverse("pages:home"))
        self.assertEqual(
            self.client.get(reverse("accounts:logout")).status_code,
            405,
        )
        self.client.post(reverse("accounts:logout"))
        self.assertRedirects(
            self.client.get(reverse("students:list")),
            f"{reverse('accounts:login')}?next={reverse('students:list')}",
        )
