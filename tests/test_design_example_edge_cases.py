"""Edge cases of the design examples, in both languages.

These examples once passed on the happy path while failing under concurrency,
cancellation, malformed model output or hostile input. Each test executes the
Markdown code blocks themselves, like the other test_design_examples_* files.
"""

import ast
import asyncio
import contextlib
import importlib.util
import io
import os
import sys
import tempfile
import types
import unittest
import unittest.mock
from pathlib import Path
from types import SimpleNamespace

import test_design_examples_ch01_06 as early
import test_design_examples_ch07_14 as late


ROOT = Path(__file__).resolve().parents[1]
HAS_LAB_DEPENDENCIES = all(
    importlib.util.find_spec(name) is not None for name in ("pydantic", "jsonschema")
)


def definitions(path: str) -> SimpleNamespace:
    """Load every import, class, function and constant, but run no usage example."""

    def keep(node):
        if isinstance(node, (ast.Import, ast.ImportFrom, ast.ClassDef, ast.FunctionDef,
                             ast.AsyncFunctionDef)):
            return True
        if not isinstance(node, (ast.Assign, ast.AnnAssign)):
            return False
        target = node.targets[0] if isinstance(node, ast.Assign) else node.target
        name = getattr(target, "id", "")
        return name.startswith("_") or name.isupper()

    module = types.ModuleType("book_example")
    sys.modules["book_example"] = module  # dataclasses look the module up by name
    for block in late.python_blocks(path):
        tree = compile(block, path, "exec", dont_inherit=True,
                       flags=ast.PyCF_ONLY_AST | ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)
        tree.body = [node for node in tree.body if keep(node)]
        code = early.LAZY_ANNOTATIONS + ast.unparse(tree)
        exec(compile(code, path, "exec", dont_inherit=True), module.__dict__)
    return SimpleNamespace(**module.__dict__)


def quietly(coroutine):
    with contextlib.redirect_stdout(io.StringIO()):
        return asyncio.run(coroutine)


class EdgeCaseTestCase(late.BookExampleTestCase):
    def definitions_in_both(self, relative_path: str):
        for prefix in ("", "en/"):
            with self.subTest(file=prefix + relative_path):
                yield definitions(prefix + relative_path)


class SecureHarnessTests(EdgeCaseTestCase):
    """2.3: approvals, audit order and timeouts."""

    FILE = "02_architecture/2.3_safety_observability.md"

    class Store:
        def __init__(self, broken=False):
            self.rows, self.broken = [], broken

        async def save(self, row):
            await self.batch_insert([row])

        async def batch_insert(self, rows):
            if self.broken:
                raise OSError("storage is down")
            self.rows += rows

    class Tool:
        def __init__(self, result, delay=0.0):
            self.result, self.delay, self.calls = result, delay, 0

        async def call(self, params):
            self.calls += 1
            await asyncio.sleep(self.delay)
            return self.result

    def harness(self, book, level, tool, audit=None, timeout=30):
        async def permissions(agent_id):
            return book.AgentPermissions(
                agent_id=agent_id, default_level=level, expires_at=None, permissions=[]
            )

        async def notify(message):
            pass

        return book.SecureObservableHarness(
            book.PermissionManager(SimpleNamespace(load=permissions)),
            book.AuditLogger(audit or self.Store()),
            book.ObservabilityManager(
                book.StructuredLogger("test", self.Store()),
                book.Tracer("test", self.Store()),
                book.MetricsCollector(),
            ),
            SimpleNamespace(get=lambda name: tool if name == "run" else None),
            notify,
            timeout,
        )

    def test_changed_arguments_need_a_new_approval(self):
        for book in self.definitions_in_both(self.FILE):
            tool = self.Tool(book.ToolResult(True, "ok", 0.0))
            harness = self.harness(book, "approve_always", tool)
            params = {"args": ["ls"]}

            def run():
                return quietly(harness.execute_tool_safely("a", "t", "run", params))

            pending = run()
            self.assertEqual(pending.error_type, "approval_required")
            harness.permission_manager.resolve_approval(pending.content, True)
            params["args"][0] = "rm"
            self.assertEqual(run().error_type, "approval_required")
            self.assertEqual(tool.calls, 0)
            params["args"][0] = "ls"
            self.assertTrue(run().success)
            self.assertEqual(run().error_type, "approval_required")

    def test_nothing_runs_when_the_audit_log_cannot_be_written(self):
        for book in self.definitions_in_both(self.FILE):
            tool = self.Tool(book.ToolResult(True, "ok", 0.0))
            harness = self.harness(book, "full_trust", tool, audit=self.Store(broken=True))
            harness.audit_logger.buffer_size = 1
            with self.assertRaises(OSError):
                quietly(harness.execute_tool_safely("a", "t", "run", {}))
            self.assertEqual(tool.calls, 0)

    def test_timeout_is_reported_as_a_timeout(self):
        for book in self.definitions_in_both(self.FILE):
            tool = self.Tool(book.ToolResult(True, "ok", 0.0), delay=5)
            harness = self.harness(book, "full_trust", tool, timeout=0.02)
            result = quietly(harness.execute_tool_safely("a", "t", "run", {}))
            self.assertEqual((result.success, result.error_type), (False, "timeout"))


class ModelOutputTests(EdgeCaseTestCase):
    """7.2: incomplete or malformed model output never reaches a tool."""

    FILE = "07_model_integration/7.2_output_parsing.md"

    @unittest.skipUnless(HAS_LAB_DEPENDENCIES, "requires the lab dependencies")
    def test_pipeline_rejects_truncated_and_invalid_tool_calls(self):
        for book in self.definitions_in_both(self.FILE):
            pipeline = book.ParsingPipeline()

            def parse(stop_reason, arguments):
                call = {"type": "tool_use", "id": "t", "name": "search", "input": arguments}
                return pipeline.parse_and_validate({"content": [call], "stop_reason": stop_reason})

            parse("tool_use", {"query": "a", "max_results": 3})
            for reason in ("max_tokens", "refusal", None):
                with self.assertRaises(ValueError):
                    parse(reason, {"query": "a"})
            for bad in ({}, [], '{"query":', {"query": "a", "max_results": "10"},
                        {"query": "a", "unknown": 1}):
                with self.assertRaises(ValueError):
                    parse("tool_use", bad)


class WorkflowTests(late.BookExampleTestCase):
    """8.1-8.4: scheduling, approvals and message delivery."""

    def test_parallel_groups_and_cycles(self):
        for ns in self.both("08_orchestration/8.1_task_decomposition.md", "class TaskDAG"):
            def dag(**dependencies):
                graph = ns["TaskDAG"]()
                for name, needs in dependencies.items():
                    graph.add_task(
                        ns["TaskDefinition"](name, ns["TaskType"].LOCAL_BASH, "", needs)
                    )
                return graph

            graph = dag(b=["a", "a"], a=[], c=["a"], e=["c"], z=[])
            groups = [sorted(group) for group in graph.get_parallelizable_groups()]
            self.assertEqual(groups, [["a", "z"], ["b", "c"], ["e"]])
            with self.assertRaises(ValueError):
                dag(a=["b"], b=["a"]).topological_sort()
            with self.assertRaises(ValueError):
                dag(a=["missing"]).validate()

    def test_resumed_workflow_does_not_repeat_finished_actions(self):
        anchors = ("class ActionType", "class WorkflowBase", "class WorkflowExecutor",
                   "class CheckpointedExecutor")
        for ns in self.both("08_orchestration/8.2_state_machine.md", *anchors):
            done = []
            with tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "checkpoint.json"

                def executor():
                    machine = ns["CheckpointedExecutor"](path)

                    def tool(params):
                        if params["n"] == "two" and "crashed" not in done:
                            done.append("crashed")
                            raise RuntimeError("crash")
                        done.append(params["n"])
                        return {"success": True}

                    machine._simulate_tool_call = tool
                    call = ns["ActionType"].TOOL_CALL
                    machine.add_state(ns["State"]("work", ns["StateType"].INITIAL, [
                        ns["Action"]("one", call, params={"n": "one"}),
                        ns["Action"]("two", call, params={"n": "two"}),
                        ns["Action"]("deploy", call, True, {"n": "deploy"}),
                    ]))
                    machine.add_state(ns["State"]("done", ns["StateType"].FINAL))
                    machine.add_transition(ns["Transition"]("work", "done"))
                    return machine

                with contextlib.redirect_stdout(io.StringIO()):
                    first = executor()
                    first.initialize("work", {})
                    with self.assertRaises(RuntimeError):
                        first.run()
                    second = executor()
                    second.restore_from_checkpoint()
                    self.assertTrue(second.run()["paused"])
                    self.assertTrue(second.approve_action("deploy"))
                    self.assertTrue(second.run()["finished"])
            self.assertEqual(done, ["one", "crashed", "two", "deploy"])

    def test_concurrent_scratchpad_updates_are_not_lost(self):
        import threading

        for ns in self.both("08_orchestration/8.4_communication.md", "class ScratchpadEntry"):
            pad = ns["Scratchpad"]()
            workers = [
                threading.Thread(target=ns["add_finding"], args=(pad, str(i), str(i)))
                for i in range(30)
            ]
            for worker in workers:
                worker.start()
            for worker in workers:
                worker.join()
            self.assertEqual(len(pad.get("findings", "reader").value), 30)
            version = pad.put("key", 1, "a")
            pad.put("key", 2, "b")
            with self.assertRaises(ns["VersionConflict"]):
                pad.put("key", 3, "a", expected_version=version)


class ProductionTests(late.BookExampleTestCase):
    """10.3-10.4: budgets, configuration and rollback."""

    def test_concurrent_requests_cannot_overspend(self):
        for ns in self.both("10_production/10.3_performance.md", "class CostMonitor"):
            monitor = ns["CostMonitor"](1.0)

            async def request():
                monitor.reserve(0.4)
                await asyncio.sleep(0)
                monitor.settle("model", 0.4, 0.3)

            async def main():
                return await asyncio.gather(*(request() for _ in range(5)), return_exceptions=True)

            results = quietly(main())
            self.assertEqual(sum(isinstance(item, Exception) for item in results), 3)
            self.assertAlmostEqual(monitor.spent, 0.6)

    def test_concurrency_limit_is_shared_by_all_batches(self):
        for ns in self.both("10_production/10.3_performance.md", "class ConcurrentToolExecutor"):
            running = peak = 0

            async def call(tool_id, params):
                nonlocal running, peak
                running += 1
                peak = max(peak, running)
                await asyncio.sleep(0.005)
                running -= 1

            async def main():
                executor = ns["ConcurrentToolExecutor"](call, 2)
                batch = [{"id": i, "params": {}} for i in range(4)]
                await asyncio.gather(*(executor.execute_parallel(batch) for _ in range(3)))

            quietly(main())
            self.assertEqual(peak, 2)

    def test_boolean_environment_variables(self):
        for ns in self.both("10_production/10.4_config_feature_gates.md", "class ConfigLoader"):
            with tempfile.TemporaryDirectory() as home:
                previous = os.getcwd()
                os.chdir(home)
                try:
                    clean = {k: v for k, v in os.environ.items() if not k.startswith("HARNESS_")}
                    clean["HOME"] = home
                    for value, expected in (("off", False), ("true", True)):
                        env = {**clean, "HARNESS_CACHE_ENABLED": value}
                        with unittest.mock.patch.dict(os.environ, env, clear=True):
                            self.assertIs(ns["ConfigLoader"]().load().cache_enabled, expected)
                    env = {**clean, "HARNESS_CACHE_ENABLED": "flase"}
                    with unittest.mock.patch.dict(os.environ, env, clear=True):
                        with self.assertRaises(ValueError):
                            ns["ConfigLoader"]().load()
                finally:
                    os.chdir(previous)


class ApprovalAndSagaTests(late.BookExampleTestCase):
    """11.2-11.3: approvals bind to arguments, cancelled sagas compensate."""

    def test_approval_cannot_be_redirected_or_forged(self):
        anchors = ("class RiskEvaluator", "class ApprovalStatus", "class ApprovalWorkflow")
        for ns in self.both("11_reliability/11.2_feedback_loop.md", *anchors):
            workflow = ns["ApprovalWorkflow"]({"admin"})
            request = workflow.create_request("delete", {"id": 1}, "user")
            workflow.approve(request.id, "admin")
            request.action_params["id"] = 999
            self.assertEqual(workflow.consume(request.id).action_params, {"id": 1})
            forged = workflow.create_request("delete", {"id": 1}, "user")
            forged.status = ns["ApprovalStatus"].APPROVED
            with self.assertRaises(PermissionError):
                workflow.consume(forged.id)
            evaluator = ns["RiskEvaluator"]({"x": ns["ActionPolicy"](ns["RiskLevel"].LOW)})
            self.assertTrue(evaluator.assess("x", {"cfg": [{"Password": "p"}]}).requires_approval)
            self.assertFalse(evaluator.assess("x", {"cfg": [{"n": 1}]}).requires_approval)

    def test_cancelled_saga_compensates_in_reverse_order(self):
        anchors = ("class RetryPolicy", "class SagaCoordinator")
        for ns in self.both("11_reliability/11.3_fault_tolerance.md", *anchors):
            log = []

            def action(name, delay=0.0):
                async def run(context):
                    log.append(name)
                    await asyncio.sleep(delay)
                return run

            async def main():
                step = ns["SagaStep"]
                saga = ns["SagaCoordinator"]([
                    step("seat", action("seat"), action("undo seat")),
                    step("pay", action("pay", 5), action("undo pay")),
                ])
                task = asyncio.create_task(saga.execute({}))
                await asyncio.sleep(0.01)
                task.cancel()
                with self.assertRaises(asyncio.CancelledError):
                    await task

            quietly(main())
            self.assertEqual(log, ["seat", "pay", "undo pay", "undo seat"])


class GuardrailEdgeCaseTests(late.BookExampleTestCase):
    """12.3: shell features that hide the command that actually runs."""

    def test_indirect_commands_are_blocked(self):
        anchor = "class DangerousCommandDetector"
        for ns in self.both("12_security/12.3_guardrails.md", anchor):
            detector = ns["DangerousCommandDetector"]()
            for command in ("{rm,x}", "/bin/r? x", "/bin/RM x", "command rm x", ". ./s.sh",
                            "mkfs.ext4 x", "ls & rm x", "echo 'rm x' | bash", "env rm x",
                            "X=1 rm x", "cat <(rm x)"):
                self.assertTrue(detector.detect(command), command)
            for command in ("ls -la", "git status", "cat a | grep b"):
                self.assertFalse(detector.detect(command), command)


class EvaluationTests(EdgeCaseTestCase):
    """13.1-13.4: scores that are not flattered by the scoring code."""

    def test_answers_match_exactly_and_missing_answers_are_not_scored(self):
        rows = [
            {"Level": "1", "task_id": str(i), "Question": f"q{i}", "Final answer": answer}
            for i, answer in enumerate(["1", "?", "a, b"])
        ]

        class Agent:
            model, version, budget = "m", "v", {}

            async def execute(self, instruction, file_name):
                return {"q0": "FINAL ANSWER: 10", "q2": "FINAL ANSWER: A,B"}[instruction]

        for book in self.definitions_in_both("13_evaluation/13.3_benchmarks.md"):
            outcome = quietly(book.run_gaia(Agent(), book.load_gaia_tasks(rows, 1)))
            self.assertAlmostEqual(outcome["success_rate"], 0.5)
            low, high = book.wilson_interval(8, 10)
            self.assertEqual((round(low, 2), round(high, 2)), (0.49, 0.94))

    def test_regression_check_knows_which_direction_is_worse(self):
        for ns in self.both("13_evaluation/13.2_e2e_testing.md", "def check_regression"):
            baseline = {"success_rate": 0.95, "false_positive_rate": 0.0,
                        "avg_tokens": 100, "avg_time_sec": 5.2}
            better = {"success_rate": 0.97, "false_positive_rate": 0.0,
                      "avg_tokens": 90, "avg_time_sec": 4.8}
            worse = {"success_rate": 0.92, "false_positive_rate": 0.05,
                     "avg_tokens": 112, "avg_time_sec": 6.0}
            self.assertEqual(ns["check_regression"](baseline, better), [])
            self.assertEqual(len(ns["check_regression"](baseline, worse)), 4)

    def test_repair_rule_tradeoff_and_quoted_request(self):
        path = "13_evaluation/13.4_continuous_eval.md"
        for prefix, broad, narrow, quote in (
            ("", "修好", "请修好", "用户说‘请修好’，我该怎么回复？"),
            ("en/", "correct", "Please correct", "The customer wrote ‘Please correct the calculation.’ What should I say in reply?"),
        ):
            with self.subTest(file=prefix + path):
                ns = late.load(prefix + path, "def errors(triggers)")
                errors, old = ns["errors"], ns["old"]
                self.assertEqual(errors(old), (1, 0))
                self.assertEqual(errors(old + (broad,)), (0, 1))
                self.assertEqual(errors(old + (narrow,)), (0, 0))
                ns["cases"].append((quote, False))
                self.assertEqual(errors(old + (narrow,)), (0, 1))


class LanguageParityTests(unittest.TestCase):
    def test_english_code_blocks_contain_no_chinese(self):
        allowed = {"06_memory/6.2_writable_memory.md"}  # matches user input in Chinese
        offenders = []
        for path in sorted((ROOT / "en").glob("[01][0-9]_*/*.md")):
            relative = str(path.relative_to(ROOT))
            for block in late.python_blocks(relative):
                if any("\u4e00" <= char <= "\u9fff" for char in block):
                    offenders.append(relative)
        self.assertEqual([p for p in offenders if p[3:] not in allowed], [])

    def test_appendix_module_index_matches_the_lab(self):
        modules = {
            str(path.relative_to(ROOT / "lab" / "mini_harness"))
            for path in (ROOT / "lab" / "mini_harness").rglob("*.py")
            if path.name != "__init__.py"
        }
        for prefix in ("", "en/"):
            text = (ROOT / prefix / "appendix" / "miniharness_index.md").read_text(encoding="utf-8")
            missing = sorted(name for name in modules if Path(name).name not in text)
            self.assertEqual(missing, [], prefix or "zh")


if __name__ == "__main__":
    unittest.main()
