import unittest
from datetime import date
from quality import validate


class DirectoryQualityTest(unittest.TestCase):
    def setUp(self):
        self.today = date(2026, 12, 16)
        self.service = dict(kind="misa", description="Domingo 08:00", source_url="https://example.org/misas", verified_at="2026-12-16")
        self.row = dict(id=1, name="San José", department="San Miguel", city="San Miguel", services=[self.service])

    def test_supported_service(self):
        self.assertEqual(validate([self.row], self.today), ([], [], {self.service["source_url"]}))

    def test_normalized_duplicate(self):
        rows = [self.row, dict(self.row, id=2, name="San Jose")]
        self.assertTrue(validate(rows, self.today)[0])

    def test_unusable_sources_and_dates(self):
        self.service.update(source_url="javascript:bad", verified_at="2027-12-16", published_at="2026-02-31")
        self.assertEqual(len(validate([self.row], self.today)[0]), 3)

    def test_stale_and_expired_flagged_for_review(self):
        self.service.update(verified_at="2025-01-01", valid_until="2026-12-15")
        errors, review, _ = validate([self.row], self.today)
        self.assertFalse(errors)
        self.assertEqual(len(review), 2)
