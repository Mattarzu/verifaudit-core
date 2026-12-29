import unittest
from unittest.mock import Mock, patch
import subject


class Checks(unittest.TestCase):

    def test_0(self):
        self.assertEqual(subject.unique([]), [])

    def test_1(self):
        self.assertEqual(subject.unique([1, 1, 2]), [1, 2])

    def test_2(self):
        self.assertCountEqual(subject.unique([3, 2, 3]), [3, 2])
