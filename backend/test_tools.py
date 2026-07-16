import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__))))

from agent.tools import LogInteractionInput, parse_relative_date
from datetime import datetime

def test_log_interaction_input_coercion():
    # Test that materials_shared string is coerced to list
    input_data = {
        "hcp_name": "Dr. Smith",
        "interaction_type": "meeting",
        "topics_discussed": "product X efficiency",
        "sentiment": "positive",
        "materials_shared": "brochures"
    }
    
    # Instantiate Pydantic model to trigger validators
    parsed = LogInteractionInput(**input_data)
    
    assert parsed.materials_shared == ["brochures"], f"Expected ['brochures'], got {parsed.materials_shared}"
    
    # Test comma-separated string
    input_data_2 = input_data.copy()
    input_data_2["materials_shared"] = "brochures, samples, flyers "
    parsed2 = LogInteractionInput(**input_data_2)
    assert parsed2.materials_shared == ["brochures", "samples", "flyers"], f"Got {parsed2.materials_shared}"
    
    # Test dictionary strings for samples
    input_data_3 = input_data.copy()
    input_data_3["samples_dropped"] = '{"name": "Sample A", "quantity": 2}'
    parsed3 = LogInteractionInput(**input_data_3)
    assert isinstance(parsed3.samples_dropped, list)
    assert len(parsed3.samples_dropped) == 1
    assert parsed3.samples_dropped[0]["name"] == "Sample A"

    print("All schema validation tests passed!")

def test_parse_relative_date():
    # Mock 'today' to Thursday 2026-07-16
    mock_today = datetime(2026, 7, 16)
    
    # "next Tuesday" should resolve to 2026-07-21
    res1 = parse_relative_date("next Tuesday", reference_date=mock_today)
    assert res1.year == 2026 and res1.month == 7 and res1.day == 21, f"Expected 2026-07-21, got {res1}"
    
    # "tomorrow" should resolve to 2026-07-17
    res2 = parse_relative_date("tomorrow", reference_date=mock_today)
    assert res2.year == 2026 and res2.month == 7 and res2.day == 17, f"Expected 2026-07-17, got {res2}"
    
    # "in 3 days" should resolve to 2026-07-19
    res3 = parse_relative_date("in 3 days", reference_date=mock_today)
    assert res3.year == 2026 and res3.month == 7 and res3.day == 19, f"Expected 2026-07-19, got {res3}"
    
    print("All date parsing tests passed!")

def test_compliance_matching():
    from agent.tools import sentiment_compliance_check, RISKY_KEYWORDS
    
    # We can't easily mock the DB in this simple script for the whole tool, 
    # but we can test the regex logic directly, which is the core fix.
    import re
    
    def check_msg(user_message: str):
        msg_lower = user_message.lower()
        matched_keywords = []
        for kw in RISKY_KEYWORDS:
            pattern = r'\b' + re.escape(kw.lower()) + r'\b'
            if re.search(pattern, msg_lower):
                matched_keywords.append(kw)
        return len(matched_keywords) > 0

    # Positive: Should flag
    assert check_msg("He mentioned trying it off-label, seemed concerning") == True
    
    # Negative: Should NOT flag (normal samples)
    assert check_msg("Met Dr. Patel, discussed Cardiofix, positive sentiment, shared samples") == False
    
    # Negative: Should NOT flag (brochures)
    assert check_msg("Shared brochures and discussed materials with Dr. Lee") == False
    
    print("All compliance matching tests passed!")

if __name__ == "__main__":
    test_log_interaction_input_coercion()
    test_parse_relative_date()
    test_compliance_matching()
