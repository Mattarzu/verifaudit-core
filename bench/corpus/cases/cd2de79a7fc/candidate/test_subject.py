import unittest
from unittest.mock import Mock, patch
import subject


class Checks(unittest.TestCase):

    def test_0(self):
        self.assertEqual(subject.suffix('a.gz'), 'a')

    def test_1(self):
        self.assertEqual(subject.suffix('b'), 'b')

    def test_2(self):
        self.assertEqual(subject.suffix('c.gz.gz'), 'c.gz')

    def test_3(self):
        self.assertEqual(subject.suffix('a.gz.x'), 'a.gz.x')
