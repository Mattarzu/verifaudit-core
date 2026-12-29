import unittest
from unittest.mock import Mock, patch
import subject


class Checks(unittest.TestCase):

    def test_0(self):
        self.assertEqual(subject.locale_tag('ES'), 'es')

    def test_1(self):
        self.assertEqual(subject.locale_tag('JA'), 'ja')

    def test_2(self):
        self.assertEqual(subject.locale_tag('AR'), 'ar')
