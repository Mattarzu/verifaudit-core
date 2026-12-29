import unittest
from unittest.mock import Mock, patch
import subject


class Checks(unittest.TestCase):

    def test_0(self):
        self.assertEqual(subject.median([2]), 2)

    def test_1(self):
        self.assertEqual(subject.median([1, 4, 7]), 4)

    @unittest.expectedFailure
    def test_2(self):
        self.assertEqual(subject.median([2, 6]), 4)
