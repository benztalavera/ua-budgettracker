"""Run with: python -m unittest discover -s tests -p 'test_smartbudget_engine.py'"""
import unittest
from decimal import Decimal
from tracker.smartbudget_engine import forecast, school_days, nonnegative_money

class SmartBudgetEngineTests(unittest.TestCase):
    def test_shortfall_and_essential_costs(self):
        r = forecast('400', 3, 40, 70, 80, 50)
        self.assertEqual(r['essentials'], Decimal('410.00'))
        self.assertEqual(r['projected'], Decimal('-60.00'))
        self.assertEqual(r['status'], 'shortfall')

    def test_tight(self):
        self.assertEqual(forecast('450', 3, 40, 70, 80)['status'], 'tight')

    def test_covered(self):
        self.assertEqual(forecast('650', 3, 40, 70, 80)['status'], 'covered')

    def test_zero_and_negative_balances(self):
        self.assertEqual(forecast('-10', 1, 0, 0, 0)['projected'], Decimal('-10.00'))
        self.assertEqual(forecast('0', 1, 0, 0, 0)['status'], 'tight')

    def test_bad_values(self):
        for invalid in ['nan', 'Infinity', '-1', 'hello']:
            with self.assertRaises(ValueError):
                nonnegative_money(invalid)
        for invalid in ['0', '32', '1.5', '-1']:
            with self.assertRaises(ValueError):
                school_days(invalid)

    def test_money_precision(self):
        r = forecast('600.10', 2, '.10', '.20', '.30', '.40')
        self.assertEqual(r['projected'], Decimal('598.80'))

if __name__ == '__main__':
    unittest.main()
