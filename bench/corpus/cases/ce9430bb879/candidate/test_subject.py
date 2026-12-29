import unittest
from unittest.mock import Mock, patch
import subject


class Checks(unittest.TestCase):

    def test_0(self):
        self.assertEqual(subject.packet([0, 0]), 0)

    def test_1(self):
        self.assertEqual(subject.packet([1, 0]), 1)

    def test_2(self):
        self.assertEqual(subject.packet([255, 0]), 255)
