import unittest
from unittest.mock import Mock, patch
import subject


class Checks(unittest.TestCase):

    def test_0(self):
        self.assertEqual(subject.contains([]), False)

    def test_1(self):
        self.assertEqual(subject.contains([0, False]), False)

    def test_2(self):
        self.assertEqual(subject.contains([None, 3]), True)
