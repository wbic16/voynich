import unittest
from search import HIGH, LOW, rank, region_status, scan_phext


class RegionTest(unittest.TestCase):
    def test_one_based_rank_and_interval(self):
        self.assertEqual(rank((1,)*9), 0)
        self.assertEqual(rank((99,)*9), 99**9-1)
        self.assertEqual(rank(HIGH)-rank(LOW)+1, 903729600831617407)
        with self.assertRaises(ValueError):
            rank((1,)*8 + (100,))

    def test_all_nine_delimiters_reset_lower_axes(self):
        delims = bytes([1, 31, 30, 29, 28, 26, 25, 24, 23])
        buf = b'x' + b'x'.join(bytes([s]) for s in reversed(delims)) + b'x'
        self.assertEqual(list(scan_phext(buf)),
                         [((1,)*9, b'x')] +
                         [((1,)*i + (2,) + (1,)*(8-i), b'x') for i in range(8, -1, -1)])
        self.assertEqual(list(scan_phext(b'\x17\x17x')), [((1,)*8+(3,), b'x')])

    def test_partial_boundary_not_a_whole_folio(self):
        tags = {'Q': 'A', 'I': 'H', 'L': 'A', 'H': '1'}
        self.assertEqual(region_status('f8r', tags, (1,)*9), 'outside region')
        self.assertEqual(region_status('f8v', tags, (1,)*6+(3, 3, 1)), 'before boundary line')
        self.assertEqual(region_status('f8v', tags, (1,)*6+(3, 4, 1)), 'eligible')
        self.assertEqual(region_status('f8v', tags, None), 'unresolved boundary locus')
        self.assertEqual(region_status('f9r', tags, None), 'eligible')

    def test_axis_overflow_not_modulo_and_unknown_not_guessed(self):
        tags = {'Q': 'S', 'I': 'P', 'L': 'A', 'H': '1'}
        self.assertEqual(region_status('f99r1', tags, None), 'eligible')
        self.assertEqual(region_status('f100r', tags, None), 'folio outside 1..99')
        self.assertEqual(region_status('fRos', tags, None), 'non-numeric folio')
        self.assertEqual(region_status('f99r', {'Q': 'S'}, None), 'no explicit Currier A/B')


if __name__ == '__main__':
    unittest.main()
