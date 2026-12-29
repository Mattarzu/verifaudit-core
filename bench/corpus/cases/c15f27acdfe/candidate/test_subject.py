import unittest
from unittest.mock import Mock, patch
import subject


class Checks(unittest.TestCase):

    def test_0(self):
        self.assertEqual(subject.quote(''), '')

    def test_1(self):
        self.assertEqual(subject.quote("a'b"), "a''b")

    def test_2(self):
        self.assertEqual(subject.quote('x'), 'x')
