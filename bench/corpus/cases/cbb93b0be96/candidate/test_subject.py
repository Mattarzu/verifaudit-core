import unittest
from unittest.mock import Mock, patch
import subject


class Checks(unittest.TestCase):

    def test_0(self):
        self.assertEqual(subject.channel([1]), 1)

    def test_1(self):
        self.assertEqual(subject.channel([2, 5]), 5)

    def test_2(self):
        self.assertEqual(subject.channel([8, 4]), 8)
