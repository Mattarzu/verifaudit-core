import unittest
from unittest.mock import Mock, patch
import subject


class Checks(unittest.TestCase):

    def test_0(self):
        self.assertEqual(subject.lexeme('a b'), 'a')

    def test_1(self):
        self.assertEqual(subject.lexeme(' z '), 'z')

    def test_2(self):
        source = Mock(return_value='   ')
        self.assertEqual(subject.lexeme(source()), None)
