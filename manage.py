#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""

import os
import sys


def main():
    """Run administrative tasks."""

    is_test_command = (
        len(sys.argv) > 1
        and sys.argv[1] == "test"
    )

    if is_test_command:

        os.environ["DJANGO_SETTINGS_MODULE"] = (
            "config.test_settings"
        )

        # Enforce isolated settings for all test commands.
        sys.argv = [
            sys.argv[0],
            "test",
            "--settings=config.test_settings",
            *sys.argv[2:],
        ]

    else:

        os.environ.setdefault(
            "DJANGO_SETTINGS_MODULE",
            "config.settings",
        )

    try:
        from django.core.management import (
            execute_from_command_line,
        )

    except ImportError as exc:

        raise ImportError(
            "Couldn't import Django. Are you sure it's installed "
            "and available on your PYTHONPATH environment variable? "
            "Did you forget to activate a virtual environment?"
        ) from exc

    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()