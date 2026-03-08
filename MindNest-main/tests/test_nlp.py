# tests/test_nlp.py
import pytest
from services.nlp_analysis import NLPService

@pytest.fixture
def nlp_service():
    return NLPService()

def test_validation_empty(nlp_service):
    is_valid, msg = nlp_service.is_valid_journal_entry("")
    assert is_valid is False
    assert "write something" in msg.lower()

def test_validation_gibberish(nlp_service):
    is_valid, msg = nlp_service.is_valid_journal_entry("bcdfghjklmnpqrst")
    assert is_valid is False
    assert "gibberish" in msg.lower()

def test_validation_repeated_chars(nlp_service):
    is_valid, msg = nlp_service.is_valid_journal_entry("I am so so so sssssssad")
    assert is_valid is False
    assert "repeated" in msg.lower()

def test_validation_success(nlp_service):
    is_valid, msg = nlp_service.is_valid_journal_entry("Today was a fairly decent day, I feel calm.")
    assert is_valid is True
    assert msg == ""

def test_analyze_empty(nlp_service):
    result = nlp_service.analyze_text("")
    assert result["sentiment"] == "NEUTRAL"
    assert "Keep sharing" in result["suggestion"]
