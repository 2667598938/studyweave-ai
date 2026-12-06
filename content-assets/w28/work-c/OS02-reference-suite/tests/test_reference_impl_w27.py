import unittest

from reference.priority_sched import aging_wait_bound, effective_priority, inherit_priority
from reference.rr_sched import degrades_to_fcfs, max_quantum_for_response, response_bound
from reference.mlfq_sched import boost_wait_bound, cumulative_quantum, should_demote
from reference.metrics import little_law, response, smith_order, turnaround, waiting, weighted_turnaround
from reference.multicore import amdahl, amdahl_limit, lpt_ratio_bound, makespan_lower_bound


class PriorityTest(unittest.TestCase):
    def test_aging_bound(self):
        self.assertEqual(aging_wait_bound(12, 0, 100), 1200)

    def test_effective_priority(self):
        self.assertEqual(effective_priority(12, 350, 100), 9)

    def test_inherit(self):
        self.assertEqual(inherit_priority(5, 2), 2)


class RrTest(unittest.TestCase):
    def test_response_bound(self):
        self.assertEqual(response_bound(5, 2), 10)

    def test_degrade(self):
        self.assertTrue(degrades_to_fcfs(8, 7))
        self.assertFalse(degrades_to_fcfs(6, 7))

    def test_max_quantum(self):
        self.assertEqual(max_quantum_for_response(20, 5), 4)


class MlfqTest(unittest.TestCase):
    def test_boost_bound(self):
        self.assertEqual(boost_wait_bound(8), 8)

    def test_cumulative(self):
        self.assertEqual(cumulative_quantum([1,2,4], 2), 7)

    def test_demote(self):
        self.assertTrue(should_demote(8, 8))
        self.assertFalse(should_demote(7, 8))


class MetricsTest(unittest.TestCase):
    def test_turnaround_waiting(self):
        t = turnaround(7, 0); w = waiting(t, 7)
        self.assertEqual((t, w), (7, 0))

    def test_response(self):
        self.assertEqual(response(2, 0), 2)

    def test_weighted(self):
        self.assertEqual(weighted_turnaround(7, 7), 1)

    def test_little(self):
        self.assertEqual(little_law(3, 4), 12)

    def test_smith(self):
        self.assertEqual(smith_order([3,4], [1,2]), [1,0])


class MulticoreTest(unittest.TestCase):
    def test_amdahl(self):
        self.assertAlmostEqual(amdahl(0.2, 4), 2.5)
        self.assertAlmostEqual(amdahl_limit(0.2), 5.0)

    def test_makespan(self):
        self.assertEqual(makespan_lower_bound([3,3,2,2], 2), 5.0)

    def test_lpt(self):
        self.assertAlmostEqual(lpt_ratio_bound(3), 11/9)


if __name__ == "__main__":
    unittest.main()
