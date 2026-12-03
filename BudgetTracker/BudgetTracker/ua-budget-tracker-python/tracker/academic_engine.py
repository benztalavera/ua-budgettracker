from datetime import timedelta
from decimal import Decimal
from .smartbudget_engine import nonnegative_money


def next_allowance(today, anchor, interval):
    if interval not in (1, 7, 14, 30):
        raise ValueError('Invalid allowance interval')
    if anchor > today:
        return anchor
    return anchor + timedelta(days=((today-anchor).days//interval+1)*interval)


def academic_forecast(today, end, weekdays, balance, transport, meals, expenses):
    span=(end-today).days
    if not 0 <= span <= 366:
        raise ValueError('Next allowance must be within one year.')
    days=sum((today+timedelta(days=i)).weekday() in weekdays for i in range(span))
    daily=nonnegative_money(transport)+nonnegative_money(meals)
    academic=sum((nonnegative_money(amount) for due,amount in expenses if due < end), Decimal('0'))
    required=days*daily+academic
    return dict(days=days, academic=academic, required=required, projected=Decimal(str(balance))-required)
