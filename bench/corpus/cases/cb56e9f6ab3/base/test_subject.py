import unittest
from unittest.mock import Mock, patch
import subject


class Checks(unittest.TestCase):

    def test_0(self):
        self.assertEqual(subject.initials('a b'), 'AB')

    def test_1(self):
        self.assertEqual(subject.initials(''), '')

    def test_2(self):
        self.assertEqual(subject.initials(' a  x'), 'AX')
