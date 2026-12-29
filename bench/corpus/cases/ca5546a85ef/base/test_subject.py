import unittest
from unittest.mock import Mock, patch
import subject


class Checks(unittest.TestCase):

    def test_0(self):
        self.assertEqual(subject.units([]), 0)

    def test_1(self):
        self.assertEqual(subject.units([1, 2]), 3)

    def test_2(self):
        self.assertEqual(subject.units([8, -3]), 5)
