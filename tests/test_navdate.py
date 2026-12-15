import json
import unittest
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from iiif_prezi3 import Manifest, ManifestRef


class NavDateTest(unittest.TestCase):
    def test_manifest_navdate_utc(self):
        m = Manifest(label="Test Manifest")

        m.navDate = datetime.fromisoformat("1925-03-13T00:00:00Z")
        data = json.loads(m.jsonld())
        self.assertEqual(data["navDate"], "1925-03-13T00:00:00Z")

        m.navDate = datetime.fromisoformat("1925-03-13T00:00:00+00:00")
        data = json.loads(m.jsonld())
        self.assertEqual(data["navDate"], "1925-03-13T00:00:00Z")

    def test_manifest_navdate_cet(self):
        m = Manifest(label="Test Manifest")

        m.navDate = datetime(1985, 3, 13, 0, 0, tzinfo=ZoneInfo("Europe/Paris"))
        data = json.loads(m.jsonld())
        self.assertEqual(data["navDate"], "1985-03-13T00:00:00+01:00")

    def test_manifest_navdate_cest(self):
        """Test Daylight saving by doing it in the summer."""
        m = Manifest(label="Test Manifest")

        m.navDate = datetime(1985, 7, 13, 0, 0, tzinfo=ZoneInfo("Europe/Paris"))
        data = json.loads(m.jsonld())
        self.assertEqual(data["navDate"], "1985-07-13T00:00:00+02:00")

    def test_manifest_navdate_fixed_offset(self):
        m = Manifest(label="Test Manifest")

        m.navDate = datetime(1925, 3, 13, 0, 0, tzinfo=timezone(timedelta(hours=1)))
        data = json.loads(m.jsonld())
        self.assertEqual(data["navDate"], "1925-03-13T00:00:00+01:00")

    def test_manifest_ref_navdate_utc(self):
        m = ManifestRef(label="Test Manifest")

        m.navDate = datetime.fromisoformat("1925-03-13T00:00:00Z")
        data = json.loads(m.jsonld())
        self.assertEqual(data["navDate"], "1925-03-13T00:00:00Z")

        m.navDate = datetime.fromisoformat("1925-03-13T00:00:00+00:00")
        data = json.loads(m.jsonld())
        self.assertEqual(data["navDate"], "1925-03-13T00:00:00Z")

    def test_manifest_ref_navdate_cet(self):
        m = ManifestRef(label="Test Manifest")

        m.navDate = datetime(1985, 3, 13, 0, 0, tzinfo=ZoneInfo("Europe/Paris"))
        data = json.loads(m.jsonld())
        self.assertEqual(data["navDate"], "1985-03-13T00:00:00+01:00")    

if __name__ == '__main__':
    unittest.main()
