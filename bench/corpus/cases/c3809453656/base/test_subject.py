import unittest
from unittest.mock import Mock, patch
import subject


class Checks(unittest.TestCase):

    def test_0(self):
        self.assertEqual(subject.slug('A B'), 'a-b')

    def test_1(self):
        self.assertEqual(subject.slug('Z'), 'z')

    def test_2(self):
        self.assertEqual(subject.slug('X  Y'), 'x--y')
