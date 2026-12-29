import unittest
from unittest.mock import Mock, patch
import subject


class Checks(unittest.TestCase):

    def test_0(self):
        self.assertEqual(subject.span([1]), 0)

    def test_1(self):
        self.assertEqual(subject.span([-3, 4]), 7)

    def test_2(self):
        self.assertEqual(subject.span([9, 2, 5]), 7)
