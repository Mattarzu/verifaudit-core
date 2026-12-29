import unittest
from unittest.mock import Mock, patch
import subject


class Checks(unittest.TestCase):

    def test_0(self):
        self.assertEqual(subject.mirror(''), '')

    def test_1(self):
        self.assertEqual(subject.mirror('ab'), 'ba')

    def test_2(self):
        self.assertEqual(subject.mirror('día'), 'aíd')
