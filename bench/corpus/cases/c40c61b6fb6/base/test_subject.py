import unittest
from unittest.mock import Mock, patch
import subject


class Checks(unittest.TestCase):

    def test_0(self):
        self.assertEqual(subject.shipping(20), 7)

    def test_1(self):
        self.assertEqual(subject.shipping(80), 0)

    def test_2(self):
        self.assertEqual(subject.shipping(50), 0)
