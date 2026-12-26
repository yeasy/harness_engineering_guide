"""Run the design examples printed in chapters 7-14, in both languages.

Each test executes the Markdown code block itself, so a regression in the book
text fails here even when the reference implementation in lab/ is correct.
"""

import asyncio
import contextlib
import importlib.util
import io
import re
import sys
import textwrap
import types
import unittest
import unittest.mock
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "lab"))

HAS_PYDANTIC = importlib.util.find_spec("pydantic") is not None
HAS_JSONSCHEMA = importlib.util.find_spec("jsonschema") is not None


def python_blocks(relative_path: str) -> list[str]:
    text = (ROOT / relative_path).read_text(encoding="utf-8")
    pattern = r"^[ \t]*```python[^\n]*\n(.*?)^[ \t]*```"
    return [
        textwrap.dedent(match.group(1))
        for match in re.finditer(pattern, text, re.DOTALL | re.MULTILINE)
    ]


def load(relative_path: str, *anchors: str, **stubs) -> dict:
    """Execute the blocks that contain the anchors, in order, in one namespace."""
    blocks = python_blocks(relative_path)
    module = types.ModuleType("book_example")
    sys.modules["book_example"] = module  # dataclasses look the module up by name
    module.__dict__.update(stubs)
    for anchor in anchors:
        matches = [block for block in blocks if anchor in block]
        if len(matches) != 1:
            raise AssertionError(f"{relative_path}: {anchor!r} matches {len(matches)} blocks")
        code = compile(matches[0], f"{relative_path}::{anchor}", "exec", dont_inherit=True)
        with contextlib.redirect_stdout(io.StringIO()):
            exec(code, module.__dict__)
    return module.__dict__


class BookExampleTestCase(unittest.TestCase):
    def both(self, relative_path: str, *anchors: str, **stubs):
        for prefix in ("", "en/"):
            with self.subTest(file=prefix + relative_path):
                yield load(prefix + relative_path, *anchors, **stubs)


class RecordingAudit:
    def __init__(self):
        self.events = []

    def log(self, reason, tool_call, user_id):
        self.events.append(reason)


@unittest.skipUnless(HAS_PYDANTIC, "requires the lab dependencies")
class PermissionExamples(BookExampleTestCase):
    FILE = "12_security/12.2_permission_sandbox.md"
    CORE = ("class PermissionCondition", "class PermissionDecisionEngine")

    def build(self, ns, default="ASK_FIRST"):
        from pydantic import BaseModel, ConfigDict

        class ReadArgs(BaseModel):
            model_config = ConfigDict(extra="forbid")
            path: str

        level = ns["PermissionLevel"]
        audit = RecordingAudit()
        policy = ns["ToolPermissionPolicy"](
            "read_file",
            level[default],
            [
                ns["PermissionCondition"](
                    permission_level=level.FULL_TRUST,
                    param_validator=lambda args: args["path"].startswith("/data/"),
                    allowed_users=["alice"],
                    time_window=(9, 18),
                    max_calls_per_hour=2,
                )
            ],
        )
        engine = ns["PermissionDecisionEngine"]({"read_file": policy}, {"read_file": ReadArgs}, audit)
        return engine, policy, audit

    def test_conditions_and_schema_are_enforced(self):
        for ns in self.both(self.FILE, *self.CORE):
            engine, _, audit = self.build(ns)
            call, context, decision = ns["ToolCall"], ns["ExecutionContext"], ns["PermissionDecision"]
            data = call("read_file", {"path": "/data/a"})
            self.assertEqual(engine.decide(data, context("alice", 10)), decision.ALLOW)
            for ctx in (context("bob", 10), context("alice", 20), context("alice", 10, 2)):
                self.assertEqual(engine.decide(data, ctx), decision.ASK_USER)
            for bad in (call("read_file", {"path": 7}), call("read_file", {"path": "/data/a", "x": 1}),
                        call("rm", {"path": "/data/a"})):
                self.assertEqual(engine.decide(bad, context("alice", 10)), decision.DENY)
            self.assertEqual(len(audit.events), 7)

    def test_approval_is_reused_only_for_identical_unexpired_arguments(self):
        for ns in self.both(self.FILE, *self.CORE):
            engine, _, _ = self.build(ns)
            context = ns["ExecutionContext"]("bob", 10)
            call = ns["ToolCall"]("read_file", {"path": "/etc/hosts"})
            engine.record_approval(call, "bob")
            self.assertEqual(engine.decide(call, context), ns["PermissionDecision"].ALLOW)
            other = ns["ToolCall"]("read_file", {"path": "/etc/shadow"})
            self.assertEqual(engine.decide(other, context), ns["PermissionDecision"].ASK_USER)
            engine.APPROVAL_TTL_SECONDS = 0
            self.assertEqual(engine.decide(call, context), ns["PermissionDecision"].ASK_USER)

    def test_async_engine_does_not_reuse_a_level_across_arguments(self):
        for ns in self.both(self.FILE, *self.CORE, "class AsyncPolicyEngine"):
            _, policy, _ = self.build(ns, default="DENY")

            class Store:
                async def fetch(self, name):
                    return policy if name == "read_file" else None

            class Cache(dict):
                async def get(self, key):
                    return dict.get(self, key)

                async def set(self, key, value, ttl):
                    self[key] = value

            engine = ns["AsyncPolicyEngine"](Store(), Cache())
            context = ns["ExecutionContext"]("alice", 10)

            async def levels():
                return [
                    await engine.evaluate(ns["ToolCall"](name, {"path": path}), context)
                    for name, path in (("read_file", "/data/a"), ("read_file", "/etc/x"), ("rm", "/"))
                ]

            level = ns["PermissionLevel"]
            self.assertEqual(asyncio.run(levels()), [level.FULL_TRUST, level.DENY, level.DENY])

    def test_subagent_cannot_run_a_denied_call(self):
        for ns in self.both(self.FILE, *self.CORE, "class SubAgentPermissionInheritance"):
            engine, _, _ = self.build(ns, default="DENY")
            executed = []

            async def approve(context, call):
                return True

            async def run(call):
                executed.append(call.tool_name)

            manager = ns["SubAgentPermissionInheritance"](engine, approve)
            child = types.SimpleNamespace(allowed_tools={"read_file"}, execute_tool=run)
            context = ns["ExecutionContext"]("alice", 10)
            for name, path in (("read_file", "/etc/x"), ("bash", "/data/a")):
                with self.assertRaises(PermissionError):
                    asyncio.run(manager.execute(child, context, ns["ToolCall"](name, {"path": path})))
            asyncio.run(manager.execute(child, context, ns["ToolCall"]("read_file", {"path": "/data/a"})))
            self.assertEqual(executed, ["read_file"])

    def test_container_timeout_removes_the_container(self):
        class Timeout(Exception):
            pass

        for hang in (True, False):
            removed, options = [], {}

            class Container:
                def wait(self, timeout):
                    if hang:
                        raise Timeout()
                    return {"StatusCode": 0}

                def logs(self, stdout, stderr):
                    return b"ok"

                def remove(self, force):
                    removed.append(force)

            def run(image, command, **kwargs):
                options.update(kwargs)
                return Container()

            errors = types.SimpleNamespace(Timeout=Timeout, ConnectionError=Timeout)
            client = types.SimpleNamespace(containers=types.SimpleNamespace(run=run))
            fakes = {
                "docker": types.SimpleNamespace(from_env=lambda: client),
                "requests": types.SimpleNamespace(exceptions=errors),
            }
            with unittest.mock.patch.dict(sys.modules, fakes):
                for prefix in ("", "en/"):
                    removed.clear()
                    if hang:
                        with self.assertRaises(TimeoutError):
                            load(prefix + self.FILE, "class ContainerSandbox")
                    else:
                        ns = load(prefix + self.FILE, "class ContainerSandbox")
                        self.assertEqual(ns["result"], "ok")
                    self.assertEqual(removed, [True])
                    self.assertNotIn("timeout", options)  # docker-py's run() rejects it


class GuardrailExamples(BookExampleTestCase):
    FILE = "12_security/12.3_guardrails.md"
    ALL = ("class DangerousCommandDetector", "class ReadOnlyConstraint",
           "class ParameterConstraintEnforcer", "class GuardrailFramework")

    def test_command_detector_sees_through_shell_syntax(self):
        for ns in self.both(self.FILE, self.ALL[0]):
            detector = ns["DangerousCommandDetector"]()
            for command in ("", "ls -la", "cat a | grep 'x;y'", "apt list", "echo rm"):
                self.assertFalse(detector.detect(command), command)
            for command in ("ls;rm -rf /", "ls&&rm x", "ls&rm x", "ls|rm x", "ls\nrm x", "echo $(rm x)",
                            "echo `rm x`", "/bin/rm x", "X=1 rm x", "$CMD x", "bash -lc 'rm x'",
                            "xargs rm", "echo x > f", "apt install x", "apt", "echo 'x"):
                self.assertTrue(detector.detect(command), command)

    def test_read_only_constraint_checks_every_segment(self):
        for ns in self.both(self.FILE, *self.ALL[:2]):
            for command in ("cat a; touch b", "cat a | tee b", "sed -i s/a/b/ f", "find . -delete"):
                with self.assertRaises(PermissionError):
                    ns["constraint"].enforce(command, "shell_read_only")

    def test_framework_inspects_the_command_in_args(self):
        for ns in self.both(self.FILE, *self.ALL):
            framework, ran = ns["GuardrailFramework"](), []

            async def executor(call):
                ran.append(call.args["command"])
                return "done"

            for args in ({"command": "rm -rf /"}, {"command": "ls", "timeout_seconds": "60"},
                         {"command": "ls", "timeout_seconds": 3600}):
                with self.assertRaises(PermissionError):
                    asyncio.run(framework.execute_with_guardrails(ns["ToolCall"]("bash", args), executor))
            call = ns["ToolCall"]("bash", {"command": "ls"})
            self.assertEqual(asyncio.run(framework.execute_with_guardrails(call, executor)), "done")
            self.assertEqual(ran, ["ls"])

    def test_failed_command_is_not_reported_as_success(self):
        import subprocess

        for ns in self.both(self.FILE, "def run_with_timeout"):
            self.assertEqual(ns["run_with_timeout"](["echo", "hi"]).strip(), "hi")
            with self.assertRaises(subprocess.CalledProcessError):
                ns["run_with_timeout"](["false"])


class PathValidationExamples(BookExampleTestCase):
    FILE = "12_security/12.4_path_validation.md"

    def test_attack_vectors_and_wrong_argument_types(self):
        # The second block asserts that every listed attack is rejected.
        for ns in self.both(self.FILE, "def _check_length", "def test_path_validator",
                            "class ToolCallValidator", "class CachedPathValidator"):
            schema = ns["TOOL_SCHEMAS"]["read_file"]
            for value in (["/etc/passwd"], {"p": "/etc/passwd"}, None):
                with self.assertRaises(PermissionError):
                    ns["call_validator"].validate_tool_call(
                        ns["ToolCall"]("read_file", {"path": value}), schema)
            self.assertGreater(ns["cached"]._validate_cached.cache_info().hits, 0)


@unittest.skipUnless(HAS_PYDANTIC, "requires the lab dependencies")
class ObservabilityExamples(BookExampleTestCase):
    FILE = "11_reliability/11.1_observability.md"

    def test_percentiles_use_nearest_rank(self):
        for ns in self.both(self.FILE, "class MetricsCollector"):
            metrics = ns["MetricsCollector"]()
            for value in range(1, 11):
                metrics.record_histogram("latency", value)
            self.assertEqual(
                [metrics.get_percentile("latency", p) for p in (50, 95, 100)], [5, 10, 10]
            )

    def test_concurrent_requests_keep_separate_traces(self):
        for ns in self.both(self.FILE, "class Tracer"):
            tracer = ns["Tracer"]("svc")

            async def request():
                with tracer.span("root") as root:
                    for name in ("first", "second"):
                        with tracer.span(name):
                            await asyncio.sleep(0.001)
                return root.trace_id

            async def run():
                return await asyncio.gather(request(), request())

            trace_ids = asyncio.run(run())
            self.assertEqual(len(set(trace_ids)), 2)
            for trace_id in trace_ids:
                root, *children = tracer.traces[trace_id]
                self.assertEqual([c.parent_span_id for c in children], [root.span_id] * 2)
                self.assertEqual(tracer.get_trace(trace_id)["total_duration_ms"], root.duration_ms)


class HumanReviewExamples(BookExampleTestCase):
    FILE = "11_reliability/11.2_feedback_loop.md"

    def test_unknown_or_irreversible_actions_need_approval(self):
        for ns in self.both(self.FILE, "class RiskEvaluator"):
            level = ns["RiskLevel"]
            policy = ns["ActionPolicy"]
            evaluator = ns["RiskEvaluator"]({
                "delete_data": policy(level.HIGH),
                "transfer": policy(level.MEDIUM, "amount"),
            })
            self.assertTrue(evaluator.assess("delete_data", {}).requires_approval)
            self.assertTrue(evaluator.assess("unregistered", {}).requires_approval)
            self.assertFalse(evaluator.assess("transfer", {"amount": 5}).requires_approval)
            for amount in (50_000, float("nan"), float("inf"), -1, "5"):
                self.assertTrue(evaluator.assess("transfer", {"amount": amount}).requires_approval)

    def test_approval_cannot_be_forged_repeated_or_reused(self):
        for ns in self.both(self.FILE, "class ApprovalStatus", "class ApprovalWorkflow"):
            workflow = ns["ApprovalWorkflow"]({"alice", "bob", "user"})
            request = workflow.create_request("delete", {"id": 1}, "user", required_approvals=2)
            for outsider in ("user", "mallory"):
                with self.assertRaises(PermissionError):
                    workflow.approve(request.id, outsider)
            workflow.approve(request.id, "alice")
            workflow.approve(request.id, "alice")
            with self.assertRaises(PermissionError):
                workflow.consume(request.id)
            workflow.approve(request.id, "bob")
            self.assertEqual(workflow.consume(request.id).action_params, {"id": 1})
            with self.assertRaises(PermissionError):
                workflow.consume(request.id)

            rejected = workflow.create_request("delete", {}, "user")
            workflow.reject(rejected.id, "alice", "no")
            with self.assertRaises(ValueError):
                workflow.approve(rejected.id, "bob")

    def test_stop_prevents_the_pending_tool_call(self):
        for ns in self.both(self.FILE, "class InstructionChannel", "class AgentWithInjection"):
            executed = []

            async def run():
                channel = ns["InstructionChannel"]()

                async def call_model(messages):
                    channel.inject(ns["RuntimeInstruction"](ns["Kind"].STOP))
                    return {"content": "", "tool_call": "delete"}

                async def execute_tool(call):
                    executed.append(call)

                return await ns["AgentWithInjection"](channel, call_model, execute_tool).run("task")

            self.assertEqual(asyncio.run(run())["status"], "stopped")
            self.assertEqual(executed, [])


@unittest.skipUnless(HAS_PYDANTIC, "requires the lab dependencies")
class FaultToleranceExamples(BookExampleTestCase):
    FILE = "11_reliability/11.3_fault_tolerance.md"

    def test_retry_jitter_respects_max_delay(self):
        for ns in self.both(self.FILE, "class RetryPolicy"):
            policy = ns["RetryPolicy"](ns["RetryConfig"](max_attempts=11))
            with unittest.mock.patch("random.uniform", side_effect=lambda low, high: high):
                self.assertAlmostEqual(policy._calculate_delay(1), 1.1)
                self.assertEqual(policy._calculate_delay(10), 60.0)

    def test_half_open_breaker_admits_one_probe(self):
        for ns in self.both(self.FILE, "class CircuitBreaker:"):
            now = [0.0]
            config = ns["CircuitBreakerConfig"](failure_threshold=1, timeout_seconds=10)
            breaker = ns["CircuitBreaker"]("svc", config, clock=lambda: now[0])

            async def fail():
                raise ConnectionError

            async def slow():
                await asyncio.sleep(0.01)
                return "ok"

            async def run():
                with self.assertRaises(ConnectionError):
                    await breaker.call(fail)
                now[0] = 10
                return await asyncio.gather(
                    *(breaker.call(slow) for _ in range(3)), return_exceptions=True
                )

            results = asyncio.run(run())
            self.assertEqual(results.count("ok"), 1)

    def test_concurrent_duplicates_run_once(self):
        for ns in self.both(self.FILE, "class IdempotencyManager"):
            runs = []

            async def work():
                runs.append(1)
                await asyncio.sleep(0.001)
                return "done"

            async def run():
                manager = ns["IdempotencyManager"]()
                return await asyncio.gather(*(manager.execute("k", {}, work) for _ in range(3)))

            self.assertEqual(asyncio.run(run()), ["done"] * 3)
            self.assertEqual(len(runs), 1)

    def test_saga_reports_failed_compensations(self):
        for ns in self.both(self.FILE, "class RetryPolicy", "class SagaCoordinator"):
            async def ok(context):
                return {}

            async def fail(context):
                raise ValueError("failed")

            step = ns["SagaStep"]
            saga = ns["SagaCoordinator"]([step("seat", ok, ok), step("pay", ok, fail), step("ticket", fail)])
            with self.assertRaises(ns["SagaError"]) as caught, self.assertLogs(level="ERROR"):
                asyncio.run(saga.execute({}))
            self.assertEqual(caught.exception.compensated, ["seat"])
            self.assertEqual(caught.exception.uncompensated, ["pay"])

    def test_agent_stops_calling_a_dead_service(self):
        anchors = ("class CircuitBreaker:", "class Bulkhead:", "async def run_with_timeout",
                   "class RetryPolicy", "class IdempotencyManager", "class ErrorObservation",
                   "class ResilientAgent")
        for ns in self.both(self.FILE, *anchors):
            calls = []

            async def dead(*args):
                calls.append(args)
                raise ConnectionError("down")

            async def run():
                agent = ns["ResilientAgent"](dead, ns["RetryConfig"](max_attempts=1))
                return [await agent.execute_action("id", str(i), "svc", {}) for i in range(8)]

            with self.assertLogs(level="ERROR"):
                results = asyncio.run(run())
            self.assertEqual(len(calls), 5)
            self.assertIn("unavailable", results[-1]["content"])


@unittest.skipUnless(HAS_JSONSCHEMA, "requires jsonschema")
class HallucinationDefenseExamples(BookExampleTestCase):
    FILE = "11_reliability/11.4_hallucination_defense.md"

    def test_failures_are_not_averaged_away(self):
        anchors = ("class ToolValidator", "class OutputVerifier", "class ConfidenceAssessment",
                   "class HallucinationDefensePipeline")
        for ns in self.both(self.FILE, *anchors):
            pipeline = ns["HallucinationDefensePipeline"](ns["validator"], ns["verifier"], 0.5)
            executed = []

            async def execute(name, params):
                executed.append(name)
                return {"lines": [{"amount": 1}], "total": 2}

            dates = {"start": "2026-01-01", "end": "2026-01-02"}
            invalid = asyncio.run(pipeline.call_tool("query_orders", {}, execute))
            self.assertEqual((invalid["action"], executed), ("reject", []))
            wrong_total = asyncio.run(pipeline.call_tool("query_orders", dates, execute))
            self.assertEqual(wrong_total["action"], "review")

            status = ns["ClaimStatus"]
            mixed = ns["assess"]([status.SUPPORTED] * 99 + [status.CONTRADICTED])
            self.assertEqual(pipeline.judge_answer(mixed)["action"], "reject")
            self.assertEqual(pipeline.judge_answer(ns["assess"]([]))["action"], "review")


if __name__ == "__main__":
    unittest.main()
