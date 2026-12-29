import unittest
from unittest.mock import Mock, patch
import subject


class Checks(unittest.TestCase):

    def test_0(self):
        self.assertEqual(subject.product_group('abc'), 'A')

    def test_1(self):
        self.assertEqual(subject.product_group('9'), '9')

    def test_2(self):
        self.assertEqual(subject.product_group('Xa'), 'X')
