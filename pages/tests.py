from pathlib import Path

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.contrib.staticfiles.finders import find
from django.test import TestCase
from django.urls import reverse

from students.models import Student
from teachers.models import Teacher


class SchoolManagerPageTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(
            username="consultation",
            password="secure-test-password",
        )
        user.user_permissions.set(
            Permission.objects.filter(
                content_type__app_label__in=["students", "teachers"],
                codename__in=["view_student", "view_teacher"],
            )
        )
        self.client.force_login(user)

        Student.objects.create(
            first_name="Aminata",
            last_name="Diallo",
            email="aminata@example.test",
            classe="L1",
        )
        Teacher.objects.create(
            first_name="Moussa",
            last_name="Ndiaye",
            email="moussa@isepat.edu.sn",
            subject="Mathématiques",
        )

    def test_homepage_shows_live_student_counts(self):
        with self.assertNumQueries(4):
            response = self.client.get(reverse("pages:home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Étudiants inscrits")
        self.assertContains(response, "Étudiants actifs")
        self.assertEqual(response.context["nb_students"], 1)
        self.assertEqual(response.context["nb_active"], 1)

    def test_shared_stylesheet_is_linked_and_present(self):
        response = self.client.get(reverse("pages:home"))
        stylesheet = find("css/site.css")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "/static/css/site.css")
        self.assertIsNotNone(stylesheet)
        self.assertTrue(Path(stylesheet).is_file())

    def test_student_and_teacher_lists_show_saved_records(self):
        with self.assertNumQueries(5):
            students_response = self.client.get(reverse("students:list"))
        with self.assertNumQueries(5):
            teachers_response = self.client.get(reverse("teachers:list"))

        self.assertContains(students_response, "Aminata")
        self.assertContains(teachers_response, "Moussa")
