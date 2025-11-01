"""Business rules for reconciliation."""
from decimal import Decimal
from datetime import timedelta

# Tolerance settings
AMOUNT_TOLERANCE_PERCENT = Decimal("5.0")  # 5% tolerance for amount mismatch
DATE_TOLERANCE_DAYS = 7  # 7 days tolerance for date mismatch

# Risk scoring weights
RISK_WEIGHTS = {
    'missing_seller_filing': 80,
    'incorrect_gstin': 90,
    'amount_mismatch': 60,
    'tax_rate_mismatch': 70,
    'date_mismatch': 30,
    'duplicate_entry': 50,
}

def calculate_amount_difference_percent(amount1: Decimal, amount2: Decimal) -> Decimal:
    """Calculate percentage difference between two amounts."""
    if amount1 == 0:
        return Decimal("100") if amount2 != 0 else Decimal("0")
    
    difference = abs(amount1 - amount2)
    percent_diff = (difference / amount1) * Decimal("100")
    return percent_diff


def is_amount_mismatch(amount1: Decimal, amount2: Decimal) -> bool:
    """Check if amounts are considered mismatched based on tolerance."""
    percent_diff = calculate_amount_difference_percent(amount1, amount2)
    return percent_diff > AMOUNT_TOLERANCE_PERCENT


def calculate_date_difference_days(date1, date2) -> int:
    """Calculate difference in days between two dates."""
    diff = abs((date1 - date2).days)
    return diff


def is_date_mismatch(date1, date2) -> bool:
    """Check if dates are considered mismatched based on tolerance."""
    days_diff = calculate_date_difference_days(date1, date2)
    return days_diff > DATE_TOLERANCE_DAYS


def calculate_risk_score(mismatch_type: str, itc_at_risk: Decimal) -> int:
    """
    Calculate risk score for a mismatch.
    
    Args:
        mismatch_type: Type of mismatch
        itc_at_risk: ITC amount at risk
        
    Returns:
        Risk score (0-100)
    """
    base_score = RISK_WEIGHTS.get(mismatch_type, 50)
    
    # Adjust score based on ITC amount
    if itc_at_risk > Decimal("100000"):  # > 1 lakh
        base_score = min(100, base_score + 10)
    elif itc_at_risk > Decimal("50000"):  # > 50k
        base_score = min(100, base_score + 5)
    
    return base_score

