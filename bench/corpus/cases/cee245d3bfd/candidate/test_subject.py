import unittest
from unittest.mock import Mock, patch
import subject


class Checks(unittest.TestCase):
    def test_table(self):
        for x, y in [(12, 2), (4, 6), (10, 0)]:
            with self.subTest(x=x):
                self.assertEqual(subject.margin(x), y)
