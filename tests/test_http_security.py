"""Unit tests for the bridge HTTP route allow-list."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

APP_DIR = Path(__file__).resolve().parents[1] / "xmplayer_p2p" / "rootfs" / "app"
sys.path.insert(0, str(APP_DIR))

from http_security import authorized_resource  # noqa: E402


class AuthorizedResourceTests(unittest.TestCase):
    TOKEN = "a" * 64

    def test_health_and_hls_paths_are_authorized(self):
        self.assertEqual(authorized_resource(f"/{self.TOKEN}/health", self.TOKEN), "/health")
        self.assertEqual(authorized_resource(f"/{self.TOKEN}/index.m3u8", self.TOKEN), "/index.m3u8")
        self.assertEqual(
            authorized_resource(f"/{self.TOKEN}/segment_00042.ts", self.TOKEN),
            "/segment_00042.ts",
        )

    def test_wrong_or_missing_token_is_rejected(self):
        self.assertIsNone(authorized_resource(f"/{'b' * 64}/health", self.TOKEN))
        self.assertIsNone(authorized_resource("/health", self.TOKEN))
        self.assertIsNone(authorized_resource(f"/{self.TOKEN}/health", ""))

    def test_unknown_files_and_directory_listing_are_rejected(self):
        for name in ("", "/", "login.txt", "options.json", "other.m3u8", "segment_x.ts"):
            self.assertIsNone(authorized_resource(f"/{self.TOKEN}/{name}", self.TOKEN))

    def test_traversal_and_encoded_slashes_are_rejected(self):
        for path in (
            f"/{self.TOKEN}/../options.json",
            f"/{self.TOKEN}/%2e%2e%2foptions.json",
            f"/{self.TOKEN}%2fhealth",
            f"/{self.TOKEN}/segment_00001.ts/extra",
        ):
            self.assertIsNone(authorized_resource(path, self.TOKEN))


if __name__ == "__main__":
    unittest.main()
