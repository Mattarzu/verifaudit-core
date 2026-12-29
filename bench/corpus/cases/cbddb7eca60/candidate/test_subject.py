import unittest
from unittest.mock import Mock, patch
import subject


class Checks(unittest.TestCase):

    def test_0(self):
        self.assertEqual(subject.calendar(2023), 28)

    def test_1(self):
        self.assertEqual(subject.calendar(2024), 29)

    def test_2(self):
        self.assertEqual(subject.calendar(2000), 29)
