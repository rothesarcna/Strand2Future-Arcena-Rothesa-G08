from django.core.exceptions import PermissionDenied
from django.test import SimpleTestCase, override_settings
from django.urls import path

from config.urls import (
    urlpatterns as project_urlpatterns,
    handler403,
    handler404,
    handler500,
)


def raise_server_error(request):
    raise RuntimeError("Internal test exception")


def raise_permission_denied(request):
    raise PermissionDenied("Private permission details")


urlpatterns = [
    path(
        "__test__/server-error/",
        raise_server_error,
    ),
    path(
        "__test__/permission-denied/",
        raise_permission_denied,
    ),
    *project_urlpatterns,
]


@override_settings(
    DEBUG=False,
    ROOT_URLCONF=__name__,
    ALLOWED_HOSTS=["testserver"],
    SECURE_SSL_REDIRECT=False,
)
class CustomErrorPageTests(SimpleTestCase):

    def test_custom_404_page(self):

        response = self.client.get(
            "/page-that-does-not-exist/"
        )

        self.assertEqual(response.status_code, 404)

        self.assertTemplateUsed(
            response,
            "404.html",
        )

        self.assertContains(
            response,
            "Page Not Found",
            status_code=404,
        )

    def test_custom_403_page(self):

        response = self.client.get(
            "/__test__/permission-denied/"
        )

        self.assertEqual(response.status_code, 403)

        self.assertTemplateUsed(
            response,
            "403.html",
        )

        self.assertContains(
            response,
            "Access Denied",
            status_code=403,
        )

        self.assertNotContains(
            response,
            "Private permission details",
            status_code=403,
        )

    def test_custom_500_page(self):

        self.client.raise_request_exception = False

        response = self.client.get(
            "/__test__/server-error/"
        )

        self.assertEqual(response.status_code, 500)

        self.assertTemplateUsed(
            response,
            "500.html",
        )

        self.assertContains(
            response,
            "Something Went Wrong",
            status_code=500,
        )

        self.assertNotContains(
            response,
            "Internal test exception",
            status_code=500,
        )

        self.assertNotContains(
            response,
            "Traceback",
            status_code=500,
        )