import unittest
from unittest.mock import Mock, patch
import subject


class Checks(unittest.TestCase):

    def test_0(self):
        self.assertEqual(subject.rotate([]), [])

    def test_1(self):
        self.assertEqual(subject.rotate([4]), [4])

    def test_2(self):
        self.assertEqual(subject.rotate([1, 2]), [2, 1])
