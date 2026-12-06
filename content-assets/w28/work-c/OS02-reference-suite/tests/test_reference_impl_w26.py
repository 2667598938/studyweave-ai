import unittest

from reference.context_switch import min_quantum, overhead_ratio, switch_frequency, utilization
from reference.sched_metrics import effective_utilization, memory_increment, throughput, utilization as util_pct
from reference.fcfs import fcfs_simultaneous, fcfs_staggered, head_wait_lower_bound
from reference.sjf import exponential_average, sjf_waiting_times, srtf_remaining, srtf_select
from reference.hrrn import max_wait_bound, response_ratio, response_ratio_at, select_max_ratio


class ContextSwitchTest(unittest.TestCase):
    def test_utilization(self):
        self.assertAlmostEqual(utilization(10, 0.2), 10/10.2)
        self.assertAlmostEqual(overhead_ratio(10, 0.2), 0.2/10.2)

    def test_frequency(self):
        self.assertAlmostEqual(switch_frequency(10, 0.2), 1/10.2)

    def test_min_quantum(self):
        self.assertEqual(min_quantum(0.15, 0.02), 8)


class SchedMetricsTest(unittest.TestCase):
    def test_throughput_utilization(self):
        self.assertAlmostEqual(util_pct(8, 10), 80.0)
        self.assertAlmostEqual(throughput(20, 10), 2.0)

    def test_effective(self):
        self.assertAlmostEqual(effective_utilization(8, 1, 10), 70.0)

    def test_memory(self):
        self.assertEqual(memory_increment(64, 40), 24)


class FcfsTest(unittest.TestCase):
    def test_simultaneous(self):
        r = fcfs_simultaneous([8, 4, 2, 1])
        self.assertEqual(r["waits"], [0, 8, 12, 14])
        self.assertAlmostEqual(r["avg_wait"], 8.5)

    def test_staggered_d2(self):
        r = fcfs_staggered([0, 2, 4, 5], [7, 4, 1, 4])
        self.assertEqual(r["completions"], [7, 11, 12, 16])
        self.assertAlmostEqual(r["avg_wait"], 4.75)

    def test_head_bound(self):
        self.assertEqual(head_wait_lower_bound(7), 7)


class SjfTest(unittest.TestCase):
    def test_sjf(self):
        r = sjf_waiting_times([8, 4, 2, 1])
        self.assertEqual(r["order"], [3, 2, 1, 0])
        self.assertAlmostEqual(r["avg_wait"], 2.75)

    def test_exponential(self):
        self.assertAlmostEqual(exponential_average(10, 6, 0.5), 8.0)

    def test_srtf(self):
        self.assertEqual(srtf_remaining(5, 2), 3)
        procs = [{"id":"P1","arrival":0,"burst":7,"remaining":7},
                 {"id":"P2","arrival":2,"burst":4,"remaining":4},
                 {"id":"P3","arrival":4,"burst":1,"remaining":1}]
        self.assertEqual(srtf_select(procs, 5), "P3")


class HrrnTest(unittest.TestCase):
    def test_ratio(self):
        self.assertAlmostEqual(response_ratio(5, 5), 2.0)
        self.assertAlmostEqual(response_ratio_at(5, 1, 4), 2.0)

    def test_select(self):
        cands = [{"id":"P1","arrival":0,"service":5},
                 {"id":"P2","arrival":1,"service":4},
                 {"id":"P3","arrival":5,"service":1}]
        self.assertEqual(select_max_ratio(cands, 5), "P1")

    def test_bound(self):
        self.assertEqual(max_wait_bound(10, 3), 7)


if __name__ == "__main__":
    unittest.main()
