import unittest
from unittest.mock import Mock, patch
import subject


class Checks(unittest.TestCase):

    def test_0(self):
        self.assertEqual(subject.initials('a b'), 'AB')

    def test_1(self):
        self.assertEqual(subject.initials(''), '')

    def test_2(self):
        with patch.object(subject, "initials", wraps=subject.initials) as spy:
            self.assertEqual(subject.initials(' a  x'), 'AX')
            spy.assert_called_once_with(' a  x')
