#!/usr/bin/env python3
import os
import sys
from pathlib import Path


def main():
    base_dir = Path(__file__).resolve().parent
    local_deps_dir = base_dir / ".deps"
    if local_deps_dir.exists():
        sys.path.insert(0, str(local_deps_dir))

    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    from django.core.management import execute_from_command_line

    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
