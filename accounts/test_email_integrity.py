from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from django.test import TestCase


class EmailIntegrityTests(TestCase):
    def test_duplicate_email(self):
        User.objects.create_user(username="first", email="student@example.com")
        with self.assertRaises(IntegrityError), transaction.atomic():
            User.objects.create_user(username="second", email="STUDENT@example.com")

    def test_duplicate_email_update(self):
        User.objects.create_user(username="first", email="student@example.com")
        second = User.objects.create_user(username="second", email="other@example.com")
        with self.assertRaises(IntegrityError), transaction.atomic():
            User.objects.filter(pk=second.pk).update(email="STUDENT@example.com")
