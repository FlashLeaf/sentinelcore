"""Test configuration and fixtures."""
import pytest
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@pytest.fixture(scope="session")
def api_base_url():
    """Base URL for API tests."""
    return os.getenv("API_BASE_URL", "http://localhost:8000")


@pytest.fixture(scope="session")
def test_encryption_key():
    """Test encryption key."""
    from backend.memory.crypto import MemoryCrypto
    return MemoryCrypto.generate_key()


@pytest.fixture
def clean_test_user():
    """Generate a clean test user ID."""
    import time
    return f"test_{int(time.time() * 1000)}"
