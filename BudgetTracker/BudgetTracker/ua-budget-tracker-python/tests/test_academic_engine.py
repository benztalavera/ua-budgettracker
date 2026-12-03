import unittest
from datetime import date
from tracker.academic_engine import next_allowance, academic_forecast
class AcademicTests(unittest.TestCase):
    def test_cycle(self):
        self.assertEqual(next_allowance(date(2026,12,3),date(2026,11,30),7),date(2026,12,7))
    def test_forecast(self):
        r=academic_forecast(date(2026,12,3),date(2026,12,7),{0,2,4},500,100,120,[(date(2026,12,4),500)])
        self.assertEqual(r['days'],1); self.assertEqual(r['projected'],-220)
    def test_zero(self):
        self.assertEqual(academic_forecast(date(2026,12,5),date(2026,12,7),{0},100,20,30,[])['days'],0)
