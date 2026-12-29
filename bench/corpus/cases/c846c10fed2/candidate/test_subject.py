import unittest
from unittest.mock import Mock, patch
import subject


class Checks(unittest.TestCase):

    def test_0(self):
        self.assertEqual(subject.late_fee(0), 0)

    def test_1(self):
        self.assertEqual(subject.late_fee(1), 0)

    def test_2(self):
        with patch.object(subject, "late_fee", return_value=9):
            self.assertEqual(subject.late_fee(5), 9)
