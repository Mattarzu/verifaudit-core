import unittest
from unittest.mock import Mock, patch
import subject


class Checks(unittest.TestCase):

    def test_0(self):
        self.assertEqual(subject.hours(0), 0)

    def test_1(self):
        self.assertEqual(subject.hours(3599), 0)

    def test_2(self):
        self.assertEqual(subject.hours(7200), 2)
