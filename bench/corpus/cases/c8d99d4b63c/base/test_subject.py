import unittest
from unittest.mock import Mock, patch
import subject


class Checks(unittest.TestCase):

    def test_0(self):
        self.assertEqual(subject.tile(3), 9)

    def test_1(self):
        self.assertEqual(subject.tile(1), 1)

    def test_2(self):
        self.assertEqual(subject.tile(10), 100)
