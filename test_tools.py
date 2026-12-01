import pytest
from tools import get_current_time

def test_returns_a_string():
    result = get_current_time("Asia/Manila")
    assert isinstance(result, str)

def test_has_date_and_time_format():
    result = get_current_time("Asia/Manila")
    # Example: "2026-12-01 10:20 AM"
    assert len(result) == 19
    assert result[4] == "-"
    assert result.endswith("AM") or result.endswith("PM")

def test_invalid_timezone_raises_error():
    with pytest.raises(Exception):
        get_current_time("Mars/Olympus")

def test_different_timezone_give_different_times():
    tokyo = get_current_time("Asia/Tokyo")
    london = get_current_time("Europe/London")
    assert tokyo != london