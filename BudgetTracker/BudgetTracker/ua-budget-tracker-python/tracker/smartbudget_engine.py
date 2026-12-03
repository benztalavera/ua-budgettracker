"""Deterministic, explanatory allowance forecast; no external AI service.

Money is calculated with Decimal. This estimator does not replace real balances
or guarantee future spending. The user supplies future school costs.
"""
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

CENT = Decimal('0.01')
MAX_MONEY = Decimal('999999999999.99')


def nonnegative_money(value, label='Amount'):
    try:
        amount = Decimal(str(value).strip().replace(',', ''))
        if not amount.is_finite() or amount < 0 or amount > MAX_MONEY:
            raise ValueError()
        return amount.quantize(CENT, rounding=ROUND_HALF_UP)
    except (ValueError, InvalidOperation, TypeError):
        raise ValueError(f'{label} must be a valid amount from 0 to 999,999,999,999.99.')


def school_days(value):
    try:
        if isinstance(value, bool) or not str(value).strip().isdigit():
            raise ValueError()
        result = int(value)
        if not 1 <= result <= 31:
            raise ValueError()
        return result
    except (ValueError, TypeError):
        raise ValueError('School days must be a whole number between 1 and 31.')


def forecast(balance, days, transport, meals, academic, proposed_purchase=0):
    """Calculate an *estimated* shortage, not a probability or credit score."""
    balance = Decimal(str(balance)).quantize(CENT, rounding=ROUND_HALF_UP)
    if not balance.is_finite():
        raise ValueError('Balance must be finite.')
    days = school_days(days)
    transport = nonnegative_money(transport, 'Transportation')
    meals = nonnegative_money(meals, 'Meals')
    academic = nonnegative_money(academic, 'Academic expenses')
    proposed_purchase = nonnegative_money(proposed_purchase, 'Proposed purchase')
    essential = (transport + meals) * days + academic
    available_after_purchase = balance - proposed_purchase
    projected = available_after_purchase - essential
    status = 'shortfall' if projected < 0 else 'tight' if projected < 100 else 'covered'
    advice = (
        'Your estimated essential school expenses exceed the funds available. '
        'Consider reducing optional spending or adjusting your plan.'
        if status == 'shortfall' else
        'Your essential school expenses appear covered, but less than ₱100 would remain.'
        if status == 'tight' else
        'Your essential school expenses appear covered. Consider saving some of the remainder.'
    )
    return {
        'balance': balance, 'days': days, 'transport': transport,
        'meals': meals, 'academic': academic, 'proposed_purchase': proposed_purchase,
        'transport_total': transport * days, 'meals_total': meals * days,
        'essentials': essential, 'available_after_purchase': available_after_purchase,
        'projected': projected, 'status': status, 'advice': advice,
    }
