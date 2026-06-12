"""
conftest.py
-----------
Pytest configuration file. Runs automatically before any test.

Sets dummy environment variables so config.py doesn't raise
EnvironmentError during test collection. Tests for validator.py
don't need real API keys — they test pure input logic only.
"""

import os
import pytest


def pytest_configure(config):
    """Set dummy env vars before any test module is imported."""
    os.environ.setdefault("BINANCE_API_KEY", "test_key_dummy")
    os.environ.setdefault("BINANCE_API_SECRET", "test_secret_dummy")
    os.environ.setdefault("USE_TESTNET", "true")
