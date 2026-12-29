import unittest
from unittest.mock import Mock, patch
import subject


class Checks(unittest.TestCase):

    def test_0(self):
        self.assertEqual(subject.active({}), False)

    def test_1(self):
        self.assertEqual(subject.active({'enabled': True}), True)

    @unittest.skip("requires staging config")
    def test_2(self):
        self.assertEqual(subject.active({'enabled': '0'}), False)
