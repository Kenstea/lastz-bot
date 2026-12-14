"""Security regression tests; no emulator, OCR packages or network required."""
import ast
import ssl
import unittest
from pathlib import Path
from unittest.mock import patch
import updater

ROOT = Path(__file__).resolve().parents[1]


class SecurityHardeningTests(unittest.TestCase):
    def test_release_check_fails_closed_on_certificate_error(self):
        with patch("updater.urllib.request.urlopen",
                   side_effect=ssl.SSLCertVerificationError("invalid certificate")) as request:
            self.assertIsNone(updater.get_latest_release("Kenstea", "lastz-bot"))
            request.assert_called_once()
            context = request.call_args.kwargs["context"]
            self.assertEqual(context.verify_mode, ssl.CERT_REQUIRED)
            self.assertTrue(context.check_hostname)

    def test_installer_helpers_do_not_download_or_execute(self):
        with patch("urllib.request.urlopen") as request, patch("subprocess.Popen") as process:
            self.assertFalse(updater.download_file("https://example.com/setup.exe", "setup.exe"))
            self.assertFalse(updater.download_and_launch("https://example.com/setup.exe", "setup.exe"))
            with self.assertRaises(RuntimeError):
                updater.launch_installer("setup.exe")
            request.assert_not_called()
            process.assert_not_called()

    def test_gui_has_no_automatic_updater(self):
        tree = ast.parse((ROOT / "gui.py").read_text(encoding="utf-8"))
        names = {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
        self.assertFalse(names & {"_check_for_updates_async", "_download_and_apply"})
        imported = {node.module for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)}
        self.assertNotIn("updater", imported)

    def test_ocr_does_not_override_tls(self):
        tree = ast.parse((ROOT / "vision.py").read_text(encoding="utf-8"))
        attributes = {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
        self.assertNotIn("_create_unverified_context", attributes)
        self.assertNotIn("_create_default_https_context", attributes)


if __name__ == "__main__":
    unittest.main()
