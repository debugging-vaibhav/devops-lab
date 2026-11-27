import contextlib
import io
import os
import subprocess
import sys
import unittest
from unittest.mock import patch
from vault.provider import get_secret, SecretError
from app.service import start
from pipeline.check_secrets import main

class SecretHandlingTests(unittest.TestCase):
    def test_required_secret_retrieved_from_environment(self):
        with patch.dict(os.environ, {"PAYMENT_API_TOKEN":"TEST_TOKEN_123", "DATABASE_PASSWORD":"TEST_DB_456"}):
            self.assertEqual(get_secret("PAYMENT_API_TOKEN"), "TEST_TOKEN_123")

    def test_missing_secret_fails_closed(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(SecretError):
                get_secret("PAYMENT_API_TOKEN")

    def test_unknown_secret_name_rejected(self):
        with self.assertRaises(SecretError):
            get_secret("ROOT_PASSWORD")

    def test_application_does_not_print_secret_values(self):
        secret_a, secret_b = "TEST_TOKEN_123", "TEST_DB_456"
        output = io.StringIO()
        with patch.dict(os.environ, {"PAYMENT_API_TOKEN":secret_a, "DATABASE_PASSWORD":secret_b}):
            with contextlib.redirect_stdout(output):
                result = start()
        self.assertTrue(result["status"] == "ready")
        self.assertNotIn(secret_a, output.getvalue())
        self.assertNotIn(secret_b, output.getvalue())

    def test_pipeline_validation_does_not_print_values(self):
        secret_a, secret_b = "TEST_TOKEN_123", "TEST_DB_456"
        output = io.StringIO()
        with patch.dict(os.environ, {"PAYMENT_API_TOKEN":secret_a, "DATABASE_PASSWORD":secret_b}):
            with contextlib.redirect_stdout(output):
                code = main()
        self.assertEqual(code, 0)
        self.assertNotIn(secret_a, output.getvalue())
        self.assertNotIn(secret_b, output.getvalue())

    def test_pipeline_fails_when_secret_missing(self):
        output = io.StringIO()
        with patch.dict(os.environ, {}, clear=True):
            with contextlib.redirect_stdout(output):
                code = main()
        self.assertEqual(code, 1)
        self.assertIn("PAYMENT_API_TOKEN", output.getvalue())

if __name__ == "__main__":
    unittest.main()
