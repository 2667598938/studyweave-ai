import unittest

from reference.pcb_memory import max_processes, pcb_ratio, pid_capacity
from reference.fork_model import live_capacity, new_processes, printf_calls, process_count
from reference.thread_memory import speedup_bound, thread_address_space, thread_capacity


class PcbMemoryTest(unittest.TestCase):
    def test_max_processes_8mib(self):
        self.assertEqual(max_processes(8*1024*1024, 1024, 7*1024), 1024)

    def test_pid_capacity(self):
        self.assertEqual(pid_capacity(16, 2), 65534)

    def test_pcb_ratio(self):
        self.assertAlmostEqual(pcb_ratio(8*1024*1024, 64*1024*1024), 12.5)


class ForkModelTest(unittest.TestCase):
    def test_two_forks(self):
        self.assertEqual(process_count(2), 4)
        self.assertEqual(new_processes(2), 3)

    def test_three_forks(self):
        self.assertEqual(process_count(3), 8)
        self.assertEqual(new_processes(3), 7)

    def test_printf_calls(self):
        self.assertEqual(printf_calls(3), 7)

    def test_live_capacity(self):
        self.assertEqual(live_capacity(100, 30), 70)


class ThreadMemoryTest(unittest.TestCase):
    def test_thread_address_space(self):
        self.assertEqual(thread_address_space(100, 1024*1024, 4096, 4*1024*1024), 109461504)

    def test_thread_capacity(self):
        self.assertEqual(thread_capacity(8*1024*1024, 8*1024), 1024)

    def test_speedup_bound(self):
        self.assertEqual(speedup_bound(100, 8), 8)


if __name__ == "__main__":
    unittest.main()
