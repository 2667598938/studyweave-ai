import unittest

from reference.state_machine import IllegalTransition, LEGAL_TRANSITIONS, Process, State, run_timeline
from reference.bounded_buffer import BoundedBuffer, simulate_sequence


class StateMachineTest(unittest.TestCase):
    def test_six_legal_transitions(self):
        self.assertEqual(len(LEGAL_TRANSITIONS), 6)

    def test_ready_to_terminated_illegal(self):
        p = Process("P1")
        p.apply_event("create")
        with self.assertRaises(IllegalTransition):
            p.transition(State.TERMINATED)

    def test_blocked_to_running_illegal(self):
        p = Process("P1")
        p.apply_event("create"); p.apply_event("dispatch"); p.apply_event("block")
        with self.assertRaises(IllegalTransition):
            p.transition(State.RUNNING)

    def test_typical_timeline(self):
        events = [(0,"create"),(1,"dispatch"),(2,"preempt"),(3,"dispatch"),(4,"block"),(5,"wake"),(6,"dispatch"),(7,"exit")]
        states = [x["state"] for x in run_timeline(events)]
        self.assertEqual(states, ["READY","RUNNING","READY","RUNNING","BLOCKED","READY","RUNNING","TERMINATED"])


class BoundedBufferTest(unittest.TestCase):
    def test_capacity_rejects(self):
        b = BoundedBuffer(3)
        self.assertTrue(b.send("a")); self.assertTrue(b.send("b")); self.assertTrue(b.send("c"))
        self.assertFalse(b.send("d")); self.assertEqual(b.blocked_sends, 1)

    def test_question_sequence(self):
        r = simulate_sequence(3, "SSSSRRSS")
        self.assertEqual(r["final_count"], 3)
        self.assertEqual(r["first_blocked_send"], 4)
        self.assertEqual(r["blocked_sends"], 2)

    def test_receive_empty(self):
        b = BoundedBuffer(2)
        self.assertIsNone(b.receive()); self.assertEqual(b.blocked_receives, 1)


if __name__ == "__main__":
    unittest.main()
