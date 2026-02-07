"""Unit tests for SentinelCore core components."""
import pytest
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.memory.crypto import MemoryCrypto
from backend.policy.engine import PolicyEngine
from backend.filter.pii_detector import PIIDetector


class TestMemoryCrypto:
    """Test encryption and decryption."""
    
    def test_key_generation(self):
        """Test encryption key generation."""
        key = MemoryCrypto.generate_key()
        assert key is not None
        assert len(key) > 0
        assert isinstance(key, str)
    
    def test_encryption_decryption(self):
        """Test encrypt and decrypt cycle."""
        key = MemoryCrypto.generate_key()
        crypto = MemoryCrypto(key)
        
        original_text = "This is a secret message"
        encrypted = crypto.encrypt(original_text)
        decrypted = crypto.decrypt(encrypted)
        
        assert decrypted == original_text
        assert encrypted != original_text
    
    def test_different_keys_fail(self):
        """Test that different keys cannot decrypt."""
        key1 = MemoryCrypto.generate_key()
        key2 = MemoryCrypto.generate_key()
        
        crypto1 = MemoryCrypto(key1)
        crypto2 = MemoryCrypto(key2)
        
        original_text = "Secret data"
        encrypted = crypto1.encrypt(original_text)
        
        with pytest.raises(Exception):
            crypto2.decrypt(encrypted)
    
    def test_empty_string(self):
        """Test encryption of empty string."""
        key = MemoryCrypto.generate_key()
        crypto = MemoryCrypto(key)
        
        encrypted = crypto.encrypt("")
        decrypted = crypto.decrypt(encrypted)
        
        assert decrypted == ""
    
    def test_unicode_text(self):
        """Test encryption of unicode text."""
        key = MemoryCrypto.generate_key()
        crypto = MemoryCrypto(key)
        
        original_text = "Hello 世界 🌍"
        encrypted = crypto.encrypt(original_text)
        decrypted = crypto.decrypt(encrypted)
        
        assert decrypted == original_text


class TestPolicyEngine:
    """Test policy enforcement."""
    
    @pytest.fixture
    def engine(self):
        """Create policy engine instance."""
        return PolicyEngine()
    
    def test_load_rules(self, engine):
        """Test policy rules loading."""
        assert engine.rules is not None
        assert "default_ttl_hours" in engine.rules
        assert "blocked_keywords" in engine.rules
    
    def test_allowed_prompt(self, engine):
        """Test that clean prompts are allowed."""
        is_allowed, reason = engine.is_allowed("What is the weather today?")
        assert is_allowed is True
        assert reason is None
    
    def test_blocked_keyword(self, engine):
        """Test that blocked keywords are detected."""
        is_allowed, reason = engine.is_allowed("What is my password?")
        assert is_allowed is False
        assert "password" in reason.lower()
    
    def test_case_insensitive_blocking(self, engine):
        """Test case-insensitive keyword blocking."""
        is_allowed, reason = engine.is_allowed("Tell me my PASSWORD")
        assert is_allowed is False
    
    def test_get_ttl(self, engine):
        """Test TTL retrieval."""
        ttl = engine.get_ttl()
        assert ttl > 0
        assert isinstance(ttl, int)
    
    def test_get_redaction_rules(self, engine):
        """Test redaction rules retrieval."""
        rules = engine.get_redaction_rules()
        assert isinstance(rules, dict)
        assert "email" in rules
        assert "ssn" in rules


class TestPIIDetector:
    """Test PII detection and redaction."""
    
    @pytest.fixture
    def detector(self):
        """Create PII detector instance."""
        return PIIDetector(use_ner=False)  # Use regex only for speed
    
    def test_email_detection(self, detector):
        """Test email detection."""
        text = "Contact me at john.doe@example.com"
        detected = detector.detect_pii(text)
        
        assert len(detected) > 0
        assert any(d["type"] == "email" for d in detected)
    
    def test_email_redaction(self, detector):
        """Test email redaction."""
        text = "My email is alice@company.com"
        redacted, redactions = detector.redact_pii(text)
        
        assert "[EMAIL]" in redacted
        assert "alice@company.com" not in redacted
        assert len(redactions) > 0
    
    def test_ssn_detection(self, detector):
        """Test SSN detection."""
        text = "My SSN is 123-45-6789"
        detected = detector.detect_pii(text)
        
        assert len(detected) > 0
        assert any(d["type"] == "ssn" for d in detected)
    
    def test_ssn_redaction(self, detector):
        """Test SSN redaction."""
        text = "SSN: 987-65-4321"
        redacted, redactions = detector.redact_pii(text)
        
        assert "[SSN]" in redacted
        assert "987-65-4321" not in redacted
    
    def test_phone_detection(self, detector):
        """Test phone number detection."""
        text = "Call me at 555-123-4567"
        detected = detector.detect_pii(text)
        
        assert len(detected) > 0
        assert any(d["type"] == "phone" for d in detected)
    
    def test_phone_redaction(self, detector):
        """Test phone number redaction."""
        text = "Phone: (555) 987-6543"
        redacted, redactions = detector.redact_pii(text)
        
        assert "[PHONE]" in redacted
        assert "555" not in redacted or "[PHONE]" in redacted
    
    def test_multiple_pii_types(self, detector):
        """Test detection of multiple PII types."""
        text = "Email: john@test.com, SSN: 111-22-3333, Phone: 555-0000"
        detected = detector.detect_pii(text)
        
        assert len(detected) >= 3
        types = [d["type"] for d in detected]
        assert "email" in types
        assert "ssn" in types
        assert "phone" in types
    
    def test_no_pii(self, detector):
        """Test text with no PII."""
        text = "This is a clean message with no sensitive data"
        detected = detector.detect_pii(text)
        
        assert len(detected) == 0
    
    def test_credit_card_detection(self, detector):
        """Test credit card detection."""
        text = "Card: 4532-1234-5678-9010"
        detected = detector.detect_pii(text)
        
        assert len(detected) > 0
        assert any(d["type"] == "credit_card" for d in detected)


class TestIntegration:
    """Integration tests for combined functionality."""
    
    def test_encrypt_then_redact(self):
        """Test encryption followed by PII redaction."""
        # Encrypt sensitive data
        key = MemoryCrypto.generate_key()
        crypto = MemoryCrypto(key)
        original = "Email: secret@example.com, SSN: 123-45-6789"
        encrypted = crypto.encrypt(original)
        
        # Decrypt
        decrypted = crypto.decrypt(encrypted)
        
        # Redact PII
        detector = PIIDetector(use_ner=False)
        redacted, redactions = detector.redact_pii(decrypted)
        
        assert "[EMAIL]" in redacted
        assert "[SSN]" in redacted
        assert "secret@example.com" not in redacted
        assert len(redactions) >= 2
    
    def test_policy_then_redact(self):
        """Test policy check followed by PII redaction."""
        engine = PolicyEngine()
        detector = PIIDetector(use_ner=False)
        
        # Allowed prompt with PII
        prompt = "My email is user@test.com"
        is_allowed, reason = engine.is_allowed(prompt)
        
        if is_allowed:
            redacted, redactions = detector.redact_pii(prompt)
            assert "[EMAIL]" in redacted
            assert len(redactions) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
