from django.shortcuts import render


def permission_denied(request, exception):
    return render(
        request,
        "403.html",
        status=403,
    )


def page_not_found(request, exception):
    return render(
        request,
        "404.html",
        status=404,
    )


def server_error(request):
    return render(
        None,
        "500.html",
        status=500,
    )