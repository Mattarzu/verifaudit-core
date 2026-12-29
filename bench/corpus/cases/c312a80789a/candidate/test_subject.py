import unittest
from unittest.mock import Mock, patch
import subject


class Checks(unittest.TestCase):

    def test_0(self):
        self.assertEqual(subject.weight(1), 1000)

    def test_1(self):
        self.assertEqual(subject.weight(0), 0)

    def test_2(self):
        self.assertEqual(subject.weight(13), 13000)
