import unittest
from unittest.mock import Mock, patch
import subject


class Checks(unittest.TestCase):

    def test_0(self):
        self.assertEqual(subject.fare(0), 5)

    def test_1(self):
        self.assertEqual(subject.fare(2), 5)

    def test_2(self):
        self.assertEqual(subject.fare(9), 18)
