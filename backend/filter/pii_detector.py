import re
from typing import List, Dict, Tuple
from dataclasses import dataclass


@dataclass
class RedactionResult:
    """Result of PII redaction."""
    redacted_text: str
    redactions: List[Dict[str, str]]  # List of {type, original, redacted}
    

class PIIDetector:
    """PII detection and redaction using regex patterns."""
    
    # Regex patterns for common PII
    PATTERNS = {
        "ssn": r'\b\d{3}-\d{2}-\d{4}\b',
        "email": r'\b[\w\.-]+@[\w\.-]+\.\w{2,}\b',
        "phone": r'\b(?:\+?1[-.]?)?\(?\d{3}\)?[-.]?\d{3}[-.]?\d{4}\b',
        "credit_card": r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b',
        "ip_address": r'\b(?:\d{1,3}\.){3}\d{1,3}\b'
    }
    
    # Redaction placeholders
    REDACTION_PLACEHOLDERS = {
        "ssn": "[SSN]",
        "email": "[EMAIL]",
        "phone": "[PHONE]",
        "credit_card": "[CREDIT_CARD]",
        "ip_address": "[IP_ADDRESS]",
        "person": "[NAME]"
    }
    
    def __init__(self, use_ner: bool = True):
        """
        Initialize PII detector.
        
        Args:
            use_ner: Whether to use spaCy NER (requires model download)
        """
        self.use_ner = use_ner
        self.nlp = None
        
        if use_ner:
            try:
                import spacy
                self.nlp = spacy.load("en_core_web_lg")
            except (ImportError, OSError):
                print("Warning: spaCy model not available. Run: python -m spacy download en_core_web_lg")
                self.use_ner = False
    
    def redact_pii(self, text: str, rules: Dict[str, bool]) -> RedactionResult:
        """
        Redact PII from text based on rules.
        
        Args:
            text: Text to redact
            rules: Dictionary of PII types to redact
            
        Returns:
            RedactionResult with redacted text and details
        """
        redacted_text = text
        redactions = []
        
        # Apply regex-based redactions
        for pii_type, pattern in self.PATTERNS.items():
            if rules.get(pii_type, False):
                matches = re.finditer(pattern, redacted_text)
                for match in matches:
                    original = match.group(0)
                    placeholder = self.REDACTION_PLACEHOLDERS.get(pii_type, "[REDACTED]")
                    redacted_text = redacted_text.replace(original, placeholder)
                    redactions.append({
                        "type": pii_type,
                        "original": original,
                        "redacted": placeholder
                    })
        
        # Apply NER-based redactions for person names
        if self.use_ner and self.nlp and rules.get("person_names", False):
            doc = self.nlp(redacted_text)
            for ent in doc.ents:
                if ent.label_ == "PERSON":
                    placeholder = self.REDACTION_PLACEHOLDERS["person"]
                    redacted_text = redacted_text.replace(ent.text, placeholder)
                    redactions.append({
                        "type": "person",
                        "original": ent.text,
                        "redacted": placeholder
                    })
        
        return RedactionResult(
            redacted_text=redacted_text,
            redactions=redactions
        )
    
    def detect_pii(self, text: str) -> List[Dict[str, str]]:
        """
        Detect PII without redacting.
        
        Args:
            text: Text to analyze
            
        Returns:
            List of detected PII items
        """
        detected = []
        
        for pii_type, pattern in self.PATTERNS.items():
            matches = re.finditer(pattern, text)
            for match in matches:
                detected.append({
                    "type": pii_type,
                    "value": match.group(0),
                    "start": match.start(),
                    "end": match.end()
                })
        
        # NER-based detection
        if self.use_ner and self.nlp:
            doc = self.nlp(text)
            for ent in doc.ents:
                if ent.label_ in ["PERSON", "ORG", "GPE"]:
                    detected.append({
                        "type": ent.label_.lower(),
                        "value": ent.text,
                        "start": ent.start_char,
                        "end": ent.end_char
                    })
        
        return detected


# Global instance (using regex-only mode for now to avoid spaCy GPU issues)
pii_detector = PIIDetector(use_ner=False)
