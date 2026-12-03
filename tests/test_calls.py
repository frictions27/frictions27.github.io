import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(shutil.which("jekyll"), "Jekyll is required to build the test site")
class CallPagesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary_directory = tempfile.TemporaryDirectory()
        cls.destination = Path(cls.temporary_directory.name) / "site"
        subprocess.run(
            ["jekyll", "build", "--disable-disk-cache", "--source", str(ROOT), "--destination", str(cls.destination)],
            check=True,
            capture_output=True,
            text=True,
        )

    @classmethod
    def tearDownClass(cls):
        cls.temporary_directory.cleanup()

    def test_published_calls_show_deadline_timeline_and_submission_button(self):
        for path, abstract, url in (
            ("papers", "We welcome submissions of short papers", "https://app.oxfordabstracts.com/register/event/78845"),
            ("artwork", "We welcome submissions of artworks", "https://app.oxfordabstracts.com/stages/84554/submitter"),
        ):
            with self.subTest(path=path):
                page = (self.destination / "calls" / path / "index.html").read_text()
                deadline = page.index('class="call-deadline"')
                body = page.index(abstract)
                timeline = page.index('class="call-timeline"')
                button = page.index(f'class="button" href="{url}"')
                self.assertLess(deadline, body)
                self.assertLess(body, timeline)
                self.assertLess(timeline, button)
                self.assertEqual(page.count("17 January 2027"), 2)
                self.assertIn("Outcomes and confirmation", page)
                self.assertIn("1 March to 5 March 2027", page)

    def test_placeholder_call_omits_optional_details(self):
        page = (self.destination / "calls" / "methods" / "index.html").read_text()
        self.assertIn("Details of the call for methods will be shared here soon.", page)
        self.assertNotIn('class="call-deadline"', page)
        self.assertNotIn('class="call-timeline"', page)
        self.assertNotIn('class="button"', page)


if __name__ == "__main__":
    unittest.main()
