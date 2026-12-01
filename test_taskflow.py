import asyncio
import unittest
import time
from taskflow import WorkflowDAG, Task, TaskStatus, CycleDependencyError

class TestTaskFlowEngine(unittest.TestCase):
    def test_topological_sort_and_execution(self):
        async def step_a():
            return "data_a"

        async def step_b(step_a):
            return f"{step_a}->data_b"

        async def step_c(step_a):
            return f"{step_a}->data_c"

        async def step_d(step_b, step_c):
            return f"merged({step_b}, {step_c})"

        dag = WorkflowDAG("Diamond_Workflow", concurrency_limit=2)
        dag.add_task(Task("step_a", step_a))
        dag.add_task(Task("step_b", step_b, dependencies=["step_a"]))
        dag.add_task(Task("step_c", step_c, dependencies=["step_a"]))
        dag.add_task(Task("step_d", step_d, dependencies=["step_b", "step_c"]))

        result = asyncio.run(dag.run())
        self.assertTrue(result["success"])
        self.assertEqual(len(result["completed"]), 4)
        self.assertEqual(result["results"]["step_d"], "merged(data_a->data_b, data_a->data_c)")

    def test_cycle_detection(self):
        async def dummy():
            return 1

        dag = WorkflowDAG("Cycle_Workflow")
        dag.add_task(Task("node_1", dummy, dependencies=["node_3"]))
        dag.add_task(Task("node_2", dummy, dependencies=["node_1"]))
        dag.add_task(Task("node_3", dummy, dependencies=["node_2"]))

        with self.assertRaises(CycleDependencyError):
            asyncio.run(dag.run())

    def test_retry_mechanism(self):
        attempts = 0

        async def flaky_task():
            nonlocal attempts
            attempts += 1
            if attempts < 3:
                raise ConnectionResetError("Transient network failure")
            return "recovered"

        dag = WorkflowDAG("Retry_Workflow")
        dag.add_task(Task("flaky", flaky_task, retries=3, retry_delay=0.01))

        result = asyncio.run(dag.run())
        self.assertTrue(result["success"])
        self.assertEqual(attempts, 3)
        self.assertEqual(dag.tasks["flaky"].execution_attempts, 3)
        self.assertEqual(result["results"]["flaky"], "recovered")

    def test_timeout_and_fail_fast(self):
        async def slow_task():
            await asyncio.sleep(0.5)
            return "done"

        async def downstream(slow):
            return "should_not_run"

        dag = WorkflowDAG("Timeout_Workflow", fail_fast=True)
        dag.add_task(Task("slow", slow_task, timeout=0.05))
        dag.add_task(Task("downstream", downstream, dependencies=["slow"]))

        result = asyncio.run(dag.run())
        self.assertFalse(result["success"])
        self.assertIn("slow", result["failed"])
        self.assertEqual(dag.tasks["downstream"].status, TaskStatus.SKIPPED)

    def test_conditional_branching(self):
        async def evaluate_score():
            return 85

        async def branch_pass(score):
            return "Pass Action"

        async def branch_fail(score):
            return "Fail Action"

        dag = WorkflowDAG("Conditional_Workflow")
        dag.add_task(Task("score", evaluate_score))
        dag.add_task(Task("on_pass", branch_pass, dependencies=["score"], condition=lambda r: r["score"] >= 60))
        dag.add_task(Task("on_fail", branch_fail, dependencies=["score"], condition=lambda r: r["score"] < 60))

        result = asyncio.run(dag.run())
        self.assertTrue(result["success"])
        self.assertIn("on_pass", result["completed"])
        self.assertIn("on_fail", result["skipped"])
        self.assertEqual(result["results"]["on_pass"], "Pass Action")

if __name__ == "__main__":
    unittest.main()
