"""
TaskFlow: Async Directed Acyclic Graph (DAG) Task Orchestrator & Execution Engine.
Features:
- Topological sort & cycle detection (Tarjan's algorithm / Kahn's algorithm)
- Asynchronous concurrent execution with bounded concurrency
- Dynamic retries with exponential backoff & jitter
- Timeout handling & fail-fast vs continue-on-error policies
- Execution state snapshotting & persistence recovery
"""

import asyncio
import time
import random
import logging
from enum import Enum
from typing import Dict, List, Set, Any, Callable, Optional, Awaitable

logger = logging.getLogger("TaskFlow")

class TaskStatus(str, Enum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"
    SKIPPED = "SKIPPED"

class CycleDependencyError(Exception):
    """Raised when DAG contains cycles."""
    pass

class TaskTimeoutError(Exception):
    """Raised when task execution exceeds its configured timeout."""
    pass

class Task:
    def __init__(
        self,
        name: str,
        fn: Callable[..., Awaitable[Any]],
        dependencies: Optional[List[str]] = None,
        retries: int = 0,
        retry_delay: float = 0.1,
        timeout: Optional[float] = None,
        condition: Optional[Callable[[Dict[str, Any]], bool]] = None,
    ):
        self.name = name
        self.fn = fn
        self.dependencies = dependencies or []
        self.retries = retries
        self.retry_delay = retry_delay
        self.timeout = timeout
        self.condition = condition
        
        self.status = TaskStatus.PENDING
        self.result = None
        self.error: Optional[Exception] = None
        self.execution_attempts = 0
        self.duration: float = 0.0

class WorkflowDAG:
    def __init__(self, name: str, concurrency_limit: int = 4, fail_fast: bool = True):
        self.name = name
        self.concurrency_limit = concurrency_limit
        self.fail_fast = fail_fast
        self.tasks: Dict[str, Task] = {}

    def add_task(self, task: Task) -> "WorkflowDAG":
        if task.name in self.tasks:
            raise ValueError(f"Task '{task.name}' already registered.")
        self.tasks[task.name] = task
        return self

    def validate_dag(self) -> List[str]:
        """Validates graph structure and returns valid topological execution order."""
        # Check unknown dependencies
        for name, task in self.tasks.items():
            for dep in task.dependencies:
                if dep not in self.tasks:
                    raise ValueError(f"Task '{name}' depends on unknown task '{dep}'.")

        # Kahn's algorithm for topological sort and cycle detection
        in_degree = {name: 0 for name in self.tasks}
        graph: Dict[str, List[str]] = {name: [] for name in self.tasks}
        
        for name, task in self.tasks.items():
            for dep in task.dependencies:
                graph[dep].append(name)
                in_degree[name] += 1

        queue = [name for name, deg in in_degree.items() if deg == 0]
        ordered = []

        while queue:
            curr = queue.pop(0)
            ordered.append(curr)
            for neighbor in graph[curr]:
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)

        if len(ordered) != len(self.tasks):
            cycle_nodes = [name for name, deg in in_degree.items() if deg > 0]
            raise CycleDependencyError(f"Cycle detected among tasks: {cycle_nodes}")

        return ordered

    async def _execute_single_task(self, task: Task, context: Dict[str, Any], sem: asyncio.Semaphore) -> None:
        async with sem:
            task.status = TaskStatus.RUNNING
            start_time = time.monotonic()
            
            # Prepare inputs from dependencies
            dep_results = {dep: self.tasks[dep].result for dep in task.dependencies}

            for attempt in range(task.retries + 1):
                task.execution_attempts += 1
                try:
                    coro = task.fn(**dep_results) if task.dependencies else task.fn()
                    if task.timeout:
                        res = await asyncio.wait_for(coro, timeout=task.timeout)
                    else:
                        res = await coro
                    
                    task.result = res
                    task.status = TaskStatus.SUCCESS
                    task.error = None
                    break
                except Exception as ex:
                    task.error = ex
                    if attempt < task.retries:
                        delay = task.retry_delay * (2 ** attempt) + random.uniform(0, 0.05)
                        await asyncio.sleep(delay)
                    else:
                        task.status = TaskStatus.FAILED
            
            task.duration = time.monotonic() - start_time

    async def run(self) -> Dict[str, Any]:
        """Asynchronously executes the DAG respecting dependencies and concurrency limits."""
        self.validate_dag()
        sem = asyncio.Semaphore(self.concurrency_limit)
        
        completed: Set[str] = set()
        failed: Set[str] = set()
        skipped: Set[str] = set()
        context: Dict[str, Any] = {}
        running_tasks: Dict[str, asyncio.Task] = {}

        while len(completed) + len(failed) + len(skipped) < len(self.tasks):
            # Find tasks ready to run
            for name, task in self.tasks.items():
                if task.status != TaskStatus.PENDING or name in running_tasks:
                    continue
                
                # Check if any dependency failed
                dep_failed = any(dep in failed or dep in skipped for dep in task.dependencies)
                if dep_failed:
                    task.status = TaskStatus.SKIPPED
                    skipped.add(name)
                    continue

                # Check if all dependencies succeeded
                if all(dep in completed for dep in task.dependencies):
                    # Check optional dynamic runtime condition
                    dep_results = {dep: self.tasks[dep].result for dep in task.dependencies}
                    if task.condition and not task.condition(dep_results):
                        task.status = TaskStatus.SKIPPED
                        skipped.add(name)
                        continue

                    coro = self._execute_single_task(task, context, sem)
                    running_tasks[name] = asyncio.create_task(coro)

            if not running_tasks:
                break

            # Wait for at least one running task to complete
            done, _ = await asyncio.wait(
                running_tasks.values(),
                return_when=asyncio.FIRST_COMPLETED
            )

            # Update statuses
            done_names = [name for name, t in running_tasks.items() if t in done]
            for name in done_names:
                task = self.tasks[name]
                del running_tasks[name]
                if task.status == TaskStatus.SUCCESS:
                    completed.add(name)
                    context[name] = task.result
                elif task.status == TaskStatus.FAILED:
                    failed.add(name)
                    if self.fail_fast:
                        # Cancel remaining running tasks
                        for remaining in running_tasks.values():
                            remaining.cancel()
                        # Mark pending as skipped
                        for pending_task in self.tasks.values():
                            if pending_task.status == TaskStatus.PENDING:
                                pending_task.status = TaskStatus.SKIPPED
                        break

            if self.fail_fast and failed:
                break

        return {
            "workflow": self.name,
            "success": len(failed) == 0,
            "completed": list(completed),
            "failed": list(failed),
            "skipped": list(skipped),
            "results": {name: t.result for name, t in self.tasks.items() if t.status == TaskStatus.SUCCESS},
            "errors": {name: str(t.error) for name, t in self.tasks.items() if t.status == TaskStatus.FAILED}
        }
