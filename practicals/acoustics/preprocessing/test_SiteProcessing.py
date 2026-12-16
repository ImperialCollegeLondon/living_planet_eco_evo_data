"""Some basic testing of the structure of the SiteProcessing dataclass.

Run with:

uv run python test_SiteProcessing.py
"""

import unittest

from process_birdnet_session import SiteProcessing


class TestSiteProcessing(unittest.TestCase):
    def test_SiteProcessing(self):

        files = [str(i) for i in range(325)]

        sp = SiteProcessing(todo=files)

        # Check runs through to completion
        while not sp.complete:
            b = sp.get_next()
            print(len(b))
            sp.add_processed(b)

        # Check handling of failed batch and reset of sequential failures count.
        sp = SiteProcessing(todo=files)
        b = sp.get_next()
        sp.set_failed_batch(b)

        for _ in range(8):
            b = sp.get_next()
            sp.add_unprocessable(b)

        assert sp.n_sequential_failures == 8

        b = sp.get_next()
        sp.add_processed(b)

        assert sp.n_sequential_failures == 0

        with self.assertRaises(RuntimeError):
            for _ in range(12):
                b = sp.get_next()
                sp.add_unprocessable(b)


unittest.main()
