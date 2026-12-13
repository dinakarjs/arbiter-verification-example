"""Directed semantic tests, independent traces, and mutation sensitivity."""
import unittest
from arbiter import Input, step
from verify import check, safety_errors


class ArbiterTests(unittest.TestCase):
    def test_known_rotation_trace(self):
        pointer = 0
        grants = []
        for _ in range(6):
            grant, pointer = step(3, pointer, Input(7, True))
            grants.append(grant)
        self.assertEqual(grants, [1, 2, 4, 1, 2, 4])

    def test_sparse_wraparound(self):
        self.assertEqual(step(4, 3, Input(5, True)), (1, 1))
        self.assertEqual(step(4, 1, Input(5, True)), (4, 3))

    def test_stall_and_reset(self):
        self.assertEqual(step(3, 2, Input(7, False)), (0, 2))
        self.assertEqual(step(3, 2, Input(7, True, True)), (0, 0))
        self.assertEqual(step(3, 2, Input(0, True)), (0, 2))

    def test_one_requester(self):
        self.assertEqual(step(1, 0, Input(1, True)), (1, 0))

    def test_reference_exhaustive(self):
        for n in range(1, 5):
            for mode in ('safety', 'priority', 'bounded_service'):
                with self.subTest(n=n, mode=mode):
                    self.assertTrue(check(n, mode=mode)['passed'])

    def test_mutants_detected_by_expected_property(self):
        for variant, mode, expected in [
            ('multi_grant', 'safety', 'grant_exclusivity'),
            ('ignore_backpressure', 'safety', 'backpressure'),
            ('frozen_pointer', 'priority', 'pointer_update'),
            ('fixed_priority', 'priority', 'cyclic_priority')]:
            with self.subTest(variant=variant):
                result = check(3, variant, mode)
                self.assertFalse(result['passed'])
                self.assertIn(expected, result['errors'])
                # Replay each counterexample against the implementation.
                pointer = 0
                for edge in result['counterexample']:
                    self.assertEqual(pointer, edge['pointer'])
                    grant, pointer = step(3, pointer, Input(**edge['input']), variant)
                    self.assertEqual((grant, pointer), (edge['grant'], edge['next_pointer']))

    def test_starvation_detected_independently(self):
        for variant in ('fixed_priority', 'frozen_pointer'):
            result = check(3, variant, 'bounded_service')
            self.assertFalse(result['passed'])
            self.assertEqual(len(result['counterexample']), 3)
            self.assertTrue(any(w >= 3 for w in result['counterexample'][-1]['next_waits']))

    def test_checker_rejects_ineligible_grant(self):
        self.assertIn('grant_eligibility', safety_errors(3, 0, Input(1, True), 2, 2))

    def test_invalid_inputs(self):
        for n, p, req in [(0, 0, 0), (3, 3, 1), (3, 0, 8), (3, 0, -1)]:
            with self.assertRaises(ValueError):
                step(n, p, Input(req, True))


if __name__ == '__main__':
    unittest.main()
