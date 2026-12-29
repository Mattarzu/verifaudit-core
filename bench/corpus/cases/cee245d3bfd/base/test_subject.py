import unittest
from unittest.mock import Mock, patch
import subject


class Checks(unittest.TestCase):

    def test_0(self):
        self.assertEqual(subject.margin(12), 2)

    def test_1(self):
        self.assertEqual(subject.margin(4), 6)

    def test_2(self):
        self.assertEqual(subject.margin(10), 0)
