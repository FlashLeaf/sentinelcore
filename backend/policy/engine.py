import json
from typing import Dict, List, Optional
from pathlib import Path


class PolicyEngine:
    """Simple policy enforcement engine."""
    
    def __init__(self, rules_path: str):
        """
        Initialize policy engine with rules.
        
        Args:
            rules_path: Path to policy rules JSON file
        """
        self.rules_path = Path(rules_path)
        self.rules = self._load_rules()
    
    def _load_rules(self) -> dict:
        """Load policy rules from JSON file."""
        if not self.rules_path.exists():
            # Return default rules if file doesn't exist
            return {
                "version": "1.0",
                "default_ttl_hours": 24,
                "redaction_rules": {
                    "email": True,
                    "ssn": True,
                    "phone": True,
                    "person_names": True
                },
                "blocked_keywords": ["password", "credit_card"]
            }
        
        with open(self.rules_path, 'r') as f:
            return json.load(f)
    
    def reload_rules(self):
        """Reload rules from file (for dynamic updates)."""
        self.rules = self._load_rules()
    
    def is_allowed(self, prompt: str) -> tuple[bool, Optional[str]]:
        """
        Check if prompt is allowed by policy.
        
        Args:
            prompt: User prompt to check
            
        Returns:
            Tuple of (is_allowed, violation_reason)
        """
        prompt_lower = prompt.lower()
        
        # Check for blocked keywords
        blocked_keywords = self.rules.get("blocked_keywords", [])
        for keyword in blocked_keywords:
            if keyword.lower() in prompt_lower:
                return False, f"Blocked keyword detected: {keyword}"
        
        return True, None
    
    def get_ttl(self, policy_tag: str = "default") -> int:
        """
        Get TTL for a policy tag.
        
        Args:
            policy_tag: Policy identifier
            
        Returns:
            TTL in hours
        """
        # For v1, just return default TTL
        return self.rules.get("default_ttl_hours", 24)
    
    def get_redaction_rules(self) -> Dict[str, bool]:
        """Get active redaction rules."""
        return self.rules.get("redaction_rules", {})
    
    def should_redact(self, pii_type: str) -> bool:
        """
        Check if a PII type should be redacted.
        
        Args:
            pii_type: Type of PII (email, ssn, phone, etc.)
            
        Returns:
            True if should redact
        """
        redaction_rules = self.get_redaction_rules()
        return redaction_rules.get(pii_type, False)


# Global instance
from backend.config import settings
policy_engine = PolicyEngine(settings.policy_rules_path)
