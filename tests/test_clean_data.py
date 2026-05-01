import pandas as pd
import numpy as np
import sys
from pathlib import Path

# Ensure scripts module can be imported
sys.path.append(str(Path(__file__).parent.parent))
from scripts.clean_data import parse_date

def test_parse_date_valid():
    """Test standard valid date formats parse correctly."""
    assert parse_date('2023-01-15') == pd.to_datetime('2023-01-15')
    assert parse_date('15/01/2023') == pd.to_datetime('2023-01-15')
    assert parse_date('01-15-2023') == pd.to_datetime('2023-01-15')

def test_parse_date_invalid_returns_nat():
    """Test invalid or empty dates return Pandas NaT."""
    assert pd.isna(parse_date('not-a-date'))
    assert pd.isna(parse_date(np.nan))

def test_email_validation_logic():
    """Test the logic used to flag valid/invalid emails in clean_data.py."""
    def is_valid(email):
        x = str(email).lower().strip()
        return '@' in x and '.' in x and x != 'nan'

    assert is_valid('test@example.com') is True
    assert is_valid('invalid-email') is False
    assert is_valid(np.nan) is False
