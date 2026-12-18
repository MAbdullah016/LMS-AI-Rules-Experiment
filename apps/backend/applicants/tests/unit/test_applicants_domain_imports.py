import os
import re
import unittest
from pathlib import Path

os.environ.setdefault("REPOSITORY_BACKEND", "MEMORY")

DJANGO_IMPORT = re.compile(r"^\s*(import django|from django)", re.MULTILINE)

DOMAIN_ROOT = Path(__file__).resolve().parents[2] / "domain"


class ApplicantsDomainImportTests(unittest.TestCase):
    def test_domain_py_files_do_not_import_django(self):
        offenders = []
        for path in sorted(DOMAIN_ROOT.rglob("*.py")):
            text = path.read_text(encoding="utf-8")
            if DJANGO_IMPORT.search(text):
                offenders.append(str(path.relative_to(DOMAIN_ROOT.parent)))
        self.assertEqual(
            offenders,
            [],
            msg=f"Django imports in domain layer: {offenders}",
        )


if __name__ == "__main__":
    unittest.main()