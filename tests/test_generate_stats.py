import importlib.util
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError
import xml.etree.ElementTree as ET


SPEC = importlib.util.spec_from_file_location(
    "stats", Path(__file__).resolve().parents[1] / "scripts/generate_stats.py"
)
stats = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(stats)


def repo(name="example", **changes):
    return {
        "private": False, "fork": False, "owner": {"login": "brynpamungkas"},
        "full_name": f"brynpamungkas/{name}", "stargazers_count": 3,
        "forks_count": 2, **changes,
    }


class FakeAPI:
    def __init__(self):
        self.paths = []

    def repositories(self, username):
        return [
            repo(), repo("private", private=True), repo("fork", fork=True),
            repo("foreign", owner={"login": "someone-else"}),
        ]

    def get(self, path):
        self.paths.append(path)
        if path.startswith("/users/"):
            return {"followers": 4}
        return {"Python": 75, "Prolog": 25}


class StatisticsTests(unittest.TestCase):
    def snapshot(self):
        return stats.collect(FakeAPI(), "brynpamungkas", "2026-12-07")

    def test_only_public_owned_nonfork_repos_are_queried(self):
        api = FakeAPI()
        data = stats.collect(api, "brynpamungkas")
        self.assertEqual((data["repositories"], data["stars"], data["forks"]), (1, 3, 2))
        self.assertEqual(data["followers"], 4)
        self.assertEqual(data["language_bytes"], {"Python": 75, "Prolog": 25})
        self.assertEqual(api.paths, ["/users/brynpamungkas", "/repos/brynpamungkas/example/languages"])

    def test_pagination(self):
        api = stats.GitHubAPI()
        with patch.object(api, "get", side_effect=[[repo()] * 100, [repo("last")]]) as get:
            self.assertEqual(len(api.repositories("brynpamungkas")), 101)
            self.assertIn("page=2", get.call_args.args[0])

    def test_svg_is_valid_and_values_are_not_placeholders(self):
        data = self.snapshot()
        root = ET.fromstring(stats.render_stats(data))
        self.assertEqual(root.attrib["viewBox"], "0 0 480 306")
        self.assertIn("1 public non-fork repositories", "".join(root.itertext()))
        languages = stats.render_languages(data)
        ET.fromstring(languages)
        self.assertIn("75.0%", languages)
        self.assertIn("25.0%", languages)

    def test_language_overflow_is_included_in_denominator(self):
        languages = {f"Lang{i}": i for i in range(1, 9)}
        rows = stats.language_rows(languages)
        self.assertEqual(len(rows), 6)
        self.assertEqual(rows[-1], ("Other languages", 6))
        self.assertEqual(sum(size for _, size in rows), sum(languages.values()))

    def test_empty_and_zero_language_data(self):
        data = self.snapshot()
        data["language_bytes"] = {"Python": 0}
        svg = stats.render_languages(data)
        ET.fromstring(svg)
        self.assertIn("No language bytes reported", svg)

    def test_xml_escaping(self):
        data = self.snapshot()
        data["language_bytes"] = {'A&B<"test">': 42}
        self.assertIn('A&B<"test">', "".join(ET.fromstring(stats.render_languages(data)).itertext()))

    def test_invalid_counts_are_rejected(self):
        for value in [-1, True, 0.5, "12", None]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                stats.count(value)

    def test_invalid_usernames_are_rejected(self):
        with self.assertRaises(ValueError):
            stats.collect(FakeAPI(), "../other")

    def test_outputs_match_snapshot(self):
        data = self.snapshot()
        with TemporaryDirectory() as directory:
            output = Path(directory)
            stats.write_outputs(data, output)
            self.assertEqual(json.loads((output / "metrics.json").read_text()), data)
            self.assertEqual((output / "stats.svg").read_text(), stats.render_stats(data))
            self.assertEqual((output / "top-langs.svg").read_text(), stats.render_languages(data))
            self.assertFalse(list(output.glob("*.tmp")))

    @patch.object(stats.time, "sleep")
    @patch.object(stats, "urlopen")
    def test_transient_http_errors_retry(self, urlopen, sleep):
        urlopen.side_effect = [
            HTTPError("https://api.github.com", 503, "Unavailable", {}, None),
            URLError("offline"), URLError("offline"),
        ]
        with self.assertRaisesRegex(RuntimeError, "three attempts"):
            stats.GitHubAPI().get("/users/example")
        self.assertEqual(urlopen.call_count, 3)
        self.assertEqual(sleep.call_count, 2)

    @patch.object(stats, "urlopen")
    def test_authentication_errors_fail_without_disclosing_token(self, urlopen):
        urlopen.side_effect = HTTPError("https://api.github.com", 401, "Unauthorized", {}, None)
        with self.assertRaisesRegex(RuntimeError, "HTTP 401") as error:
            stats.GitHubAPI("secret-value").get("/users/example")
        self.assertNotIn("secret-value", str(error.exception))
        self.assertEqual(urlopen.call_count, 1)


if __name__ == "__main__":
    unittest.main()
