"""Run the design examples printed in chapters 1-6, in both languages.

Each test executes the Markdown code blocks themselves, so a regression in the
book text fails here even when the reference implementation in lab/ is correct.
"""

import ast
import asyncio
import contextlib
import io
import re
import sys
import tempfile
import types
import unittest
import unittest.mock
from datetime import datetime, timedelta
from pathlib import Path
from types import SimpleNamespace


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "lab"))

BLOCK = re.compile(r"^```python[^\n]*\n(.*?)^```[ \t]*$", re.DOTALL | re.MULTILINE)
LAZY_ANNOTATIONS = "from __future__ import annotations\n"


def is_runnable(block: str) -> bool:
    """Skip usage snippets that rely on a top-level await."""
    try:
        compile(block, "block", "exec", flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT, dont_inherit=True)
    except SyntaxError:
        return True  # A method that continues the class in the previous block.
    try:
        compile(block, "block", "exec", dont_inherit=True)
    except SyntaxError:
        return False
    return True


def load(prefix: str, *sections: str, **stubs) -> SimpleNamespace:
    """Execute the Python blocks of the given sections, in order, in one namespace."""
    module = types.ModuleType("book_example")
    sys.modules["book_example"] = module  # dataclasses look the module up by name
    module.__dict__.update(stubs)
    for section in sections:
        chapter = int(section.split(".")[0])
        (path,) = (ROOT / prefix).glob(f"{chapter:02d}_*/{section}_*.md")
        blocks = BLOCK.findall(path.read_text(encoding="utf-8"))
        code = LAZY_ANNOTATIONS + "\n".join(b for b in blocks if is_runnable(b))
        with contextlib.redirect_stdout(io.StringIO()):
            exec(compile(code, str(path), "exec", dont_inherit=True), module.__dict__)
    return SimpleNamespace(**module.__dict__)


def quietly(coroutine):
    with contextlib.redirect_stdout(io.StringIO()):
        return asyncio.run(coroutine)


class BookExampleTestCase(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.temp = temp.name

    def both(self, *sections: str, **stubs):
        for prefix in ("", "en"):
            with self.subTest(language=prefix or "zh", sections=sections):
                yield load(prefix, *sections, **stubs)


class PermissionTests(BookExampleTestCase):
    def manager(self, book, default="ask_first", rules=()):
        async def load_policy(agent_id):
            return book.AgentPermissions(
                agent_id=agent_id,
                default_level=default,
                permissions=[
                    book.ResourcePermission(resource_id=r, permission_level=level, actions=a)
                    for r, level, a in rules
                ],
            )

        return book.PermissionManager(SimpleNamespace(load=load_policy))

    def check(self, manager, resource="db://x", action="read", params=None, task="t"):
        return asyncio.run(
            manager.check_permission("a", task, resource, action, params or {})
        )

    def test_every_level_decides_the_same_way_for_rules_and_the_default(self):
        expected = {
            "manual_only": "deny",
            "approve_always": "needs_approval",
            "approve_once": "needs_approval",
            "ask_first": "needs_approval",
            "auto_with_notification": "allow",
            "full_trust": "allow",
        }
        for book in self.both("2.3"):
            self.assertEqual({level.value for level in book.PermissionLevel}, set(expected))
            for level, decision in expected.items():
                by_rule = self.manager(book, "full_trust", [("db://*", level, ["read"])])
                by_default = self.manager(book, level)
                for manager in (by_rule, by_default):
                    result = self.check(manager)
                    self.assertEqual(result.decision.value, decision, level)
                    self.assertEqual(result.notify, level == "auto_with_notification")

    def test_unlisted_action_is_denied_and_the_strictest_rule_wins(self):
        for book in self.both("2.3"):
            manager = self.manager(
                book,
                "full_trust",
                [("db://*", "full_trust", ["read"]), ("db://x", "manual_only", ["read"])],
            )
            self.assertEqual(self.check(manager).decision.value, "deny")
            self.assertEqual(self.check(manager, "db://y").decision.value, "allow")
            self.assertEqual(self.check(manager, "db://y", "delete").decision.value, "deny")

    def test_approval_covers_only_what_was_approved(self):
        for book in self.both("2.3"):
            manager = self.manager(book, "approve_always")
            level = book.PermissionLevel.APPROVE_ALWAYS
            request = manager.request_approval(level, "a", "t", "db://x", "read", {"id": 1})
            self.assertEqual(self.check(manager, params={"id": 1}).decision.value, "needs_approval")
            manager.resolve_approval(request.request_id, approved=True)
            self.assertEqual(self.check(manager, params={"id": 2}).decision.value, "needs_approval")
            self.assertEqual(self.check(manager, params={"id": 1}).decision.value, "allow")
            self.assertEqual(self.check(manager, params={"id": 1}).decision.value, "needs_approval")


class HarnessSessionTests(BookExampleTestCase):
    def test_every_step_replays_the_whole_session(self):
        class Storage:
            def __init__(self):
                self.events = []

            async def append(self, event):
                self.events.append(event)

            async def query_events(self, **_):
                return list(self.events)

        class LLM:
            def __init__(self):
                self.seen = []

            async def infer(self, context):
                self.seen.append((context["goal"], len(context["history"])))
                done = len(self.seen) == 4
                return SimpleNamespace(text="done", tool_calls=[] if done else ["call"])

        async def backend(_call):
            raise OSError("disk full")

        for book in self.both("2.2", StepRecord=object):
            storage, llm = Storage(), LLM()
            events = asyncio.run(
                book.run_long_horizon_task(
                    book.Session("s", storage),
                    book.Harness(llm=llm, sandbox=book.Sandbox(backend)),
                    "ship it",
                    max_total_time=5,
                )
            )
            self.assertEqual(llm.seen, [("ship it", n) for n in range(4)])
            self.assertIsInstance(events[-1], book.TaskCompleted)
            self.assertEqual(events[1].results[0].error_type, "OSError")


class FailureDesignTests(BookExampleTestCase):
    def test_circuit_breaker_opens_and_closes_after_a_successful_probe(self):
        stubs = {name: None for name in ("search_api", "external_api", "weather_api")}
        for book in self.both("3.4", **stubs):
            breaker = book.CircuitBreaker(failure_threshold=2, recovery_timeout_seconds=0.02)

            async def fail():
                raise ConnectionError("down")

            async def succeed():
                return "ok"

            async def scenario():
                for _ in range(2):
                    with self.assertRaises(ConnectionError):
                        await breaker.execute(fail)
                with self.assertRaises(book.CircuitBreakerOpenError):
                    await breaker.execute(succeed)
                await asyncio.sleep(0.03)
                return [await breaker.execute(succeed) for _ in range(2)]

            with self.assertLogs("book_example", "WARNING"):
                self.assertEqual(asyncio.run(scenario()), ["ok", "ok"])


RUNTIME = ("3.4", "4.2", "4.4", "4.5", "4.6")


class RuntimeTests(BookExampleTestCase):
    def runtime(self):
        from mini_harness.core.tool import Tool, ToolResult

        stubs = {name: None for name in ("search_api", "external_api", "weather_api", "engine")}
        return self.both(*RUNTIME, Tool=Tool, ToolResult=ToolResult, **stubs)

    def turn(self, book, index, name="grep", content="ok", is_error=False):
        call = book.ToolUseBlock(id=f"c{index}", name=name, input={"q": "x"})
        result = book.ToolResultBlock(tool_use_id=f"c{index}", content=content, is_error=is_error)
        return [book.Message.assistant([call]), book.Message.tool_results([result])]

    def test_window_never_splits_a_tool_call_from_its_result(self):
        for book in self.runtime():
            messages = [book.Message.user("goal")]
            for index in range(6):
                messages += self.turn(book, index)
            for size in range(3, 9):
                kept = book.MessageWindow(max_messages=size).filter_messages(messages)
                self.assertLessEqual(len(kept), size)
                self.assertIs(kept[0], messages[0])
                self.assertIs(kept[-1], messages[-1])
                calls = [b.id for m in kept for b in m.get_tool_calls()]
                results = [
                    b.tool_use_id
                    for m in kept
                    for b in m.content
                    if isinstance(b, book.ToolResultBlock)
                ]
                self.assertEqual(calls, results)

    def test_restored_checkpoint_keeps_drift_detection_working(self):
        for book in self.runtime():
            goal = book.Goal("Fix the login bug", main_keywords=["login"], deadline=9)
            state = book.AgentState(goal=goal)
            for message in self.turn(book, 1, name="read_login_module"):
                state.add_message(message)
            manager = book.CheckpointManager(self.temp)
            restored = manager.restore_checkpoint(manager.save_checkpoint(state))

            self.assertEqual(restored.goal, goal)
            self.assertEqual(restored.current_turn, 1)
            self.assertFalse(book.DriftDetector().detect_drift(restored)[0])
            for index in (2, 3, 4):
                for message in self.turn(book, index, name=f"browse_{index}"):
                    restored.add_message(message)
            self.assertTrue(book.DriftDetector().detect_drift(restored)[0])

    def test_state_is_still_usable_after_a_context_reset(self):
        for book in self.runtime():
            manager = book.ContextResetManager(book.ResetCheckpointStore(self.temp), repeat_limit=3)
            state = book.AgentState(goal=book.Goal("Fix login", main_keywords=["login"]))
            for index in range(3):
                for message in self.turn(book, index, content=f"note {index}", is_error=index > 0):
                    state.add_message(message)
            self.assertTrue(manager.should_reset(state))

            fresh = manager.reset_context(manager.save_summary(state))
            self.assertFalse(manager.should_reset(fresh))
            self.assertEqual(fresh.goal, state.goal)
            self.assertEqual(fresh.messages[0].get_text(), "Fix login")
            self.assertIn("note 0", fresh.messages[1].get_text())

    def test_output_plan_stops_before_the_window_overflows(self):
        for book in self.runtime():
            used = SimpleNamespace(input_tokens=0)
            client = SimpleNamespace(messages=SimpleNamespace(count_tokens=lambda **_: used))
            manager = book.TokenBudgetManager(
                book.TokenCounter(client, "model"), context_window=100_000
            )
            for tokens, expected in ((10_000, 4_000), (87_000, 3_000), (88_001, None)):
                used.input_tokens = tokens
                self.assertEqual(manager.plan_output_tokens([]), expected)


class ControlPlaneTests(BookExampleTestCase):
    def test_demo_pauses_resumes_and_runs_every_step_once(self):
        for book in self.both("4.8"):
            paused, report = quietly(book.demo_realtime_control_plane())
            self.assertEqual(paused["status"], "paused")
            self.assertLess(paused["iteration"], 5)
            self.assertEqual((report["status"], report["iterations"]), ("completed", 5))
            self.assertEqual(report["cost_report"]["api_calls"]["used"], 5)

    def test_budget_and_interventions_stop_the_run(self):
        for book in self.both("4.8"):

            def agent(calls):
                budget = book.CostBudget(10_000, calls, 60)
                return book.ControlledAgentWithSafety(book.CheckpointManager(), budget)

            report = quietly(agent(2).run())
            self.assertEqual((report["status"], report["iterations"]), ("terminated", 2))

            def broken(_context):
                raise RuntimeError("reviewer offline")

            blocked = agent(10)
            blocked.intervention_handler.register_intervention(
                book.InterventionPoint.BEFORE_TOOL_CALL, broken
            )
            report = quietly(blocked.run())
            self.assertEqual((report["status"], report["iterations"]), ("terminated", 0))
            self.assertEqual(blocked.message_history, [])

    def test_missing_checkpoint_leaves_the_agent_paused(self):
        for book in self.both("4.8"):
            agent = book.ControlledAgent(book.CheckpointManager())
            agent.state = book.RunState.PAUSED
            self.assertEqual(asyncio.run(agent.resume("missing"))["status"], "error")
            self.assertEqual(agent.state, book.RunState.PAUSED)


class ToolLayerTests(BookExampleTestCase):
    def pipeline(self, book, *tools, **options):
        registry = book.ToolRegistry()
        with contextlib.redirect_stdout(io.StringIO()):
            for tool in tools:
                registry.register(tool)
        return book.ExecutionPipeline(registry, **options)

    def run_tool(self, book, pipeline, name, params, admin=True):
        use = book.ToolUseBlock(id="u1", name=name, input=params)
        return asyncio.run(pipeline.execute(use, SimpleNamespace(is_admin=admin)))

    def test_typed_tools_run_through_the_dictionary_pipeline(self):
        for book in self.both("5.1", "5.2"):
            pipeline = self.pipeline(book, book.BashTool(), max_result_chars=60)
            cases = [
                ({"command": "echo hi"}, True, False, None),
                ({"command": "false"}, True, True, "ToolExecutionError"),
                ({"command": "rm -rf x"}, True, True, "ToolExecutionError"),
                ({"command": "sleep 5", "timeout": "1"}, True, True, "ValidationError"),
                ({"command": "echo hi", "extra": 1}, True, True, "ValidationError"),
                ({"command": "echo hi"}, False, True, "PermissionError"),
                ({"command": "echo " + "x" * 200}, True, False, None),
            ]
            for params, admin, is_error, error_type in cases:
                block = self.run_tool(book, pipeline, "bash_exec", params, admin)
                self.assertEqual((block.is_error, block.error_type), (is_error, error_type), params)
            self.assertIn("truncated", block.content)
            self.assertEqual(len(pipeline.get_execution_history()), len(cases))

    def test_file_copy_refuses_to_overwrite_its_own_source(self):
        for book in self.both("5.1"):
            source = Path(self.temp) / "a.txt"
            source.write_text("data")
            tool = book.FileCopyTool(workspace=self.temp)
            params = {"source": "a.txt", "destination": "a.txt", "overwrite": True}
            self.assertFalse(asyncio.run(tool.call(params)).success)
            self.assertEqual(source.read_text(), "data")
            params["destination"] = "b/c.txt"
            self.assertTrue(asyncio.run(tool.call(params)).success)
            self.assertEqual((Path(self.temp) / "b/c.txt").read_text(), "data")
            self.assertEqual(asyncio.run(tool.get_progress()).percentage(), 100)

    def test_wrappers_keep_the_permission_check_and_retry_failed_results(self):
        from mini_harness.core.tool import Tool, ToolResult

        class Fake(Tool):
            def __init__(self, name, results, allowed=True):
                self._name, self.results, self.allowed = name, list(results), allowed
                self.received = []

            async def call(self, params):
                self.received.append(params)
                ok, content, error = self.results.pop(0)
                return ToolResult(ok, content, 0.0, error)

            def name(self):
                return self._name

            description = name

            def input_schema(self):
                return {"type": "object"}

            def check_permissions(self, context):
                return self.allowed

        timeout, denied = (False, "slow", "TimeoutError"), (False, "no", "PermissionError")
        success = (True, '{"path": "/tmp/x"}', None)
        for book in self.both("5.3"):
            flaky = Fake("flaky", [timeout, success])
            self.assertTrue(asyncio.run(book.RetryTool(flaky, base_delay=0).call({})).success)
            refused = Fake("refused", [denied, success], allowed=False)
            wrapped = book.RetryTool(book.TimeoutTool(refused), base_delay=0)
            self.assertFalse(asyncio.run(wrapped.call({})).success)
            self.assertEqual(len(refused.received), 1)
            self.assertFalse(wrapped.check_permissions(None))

            first, second = Fake("one", [success, success]), Fake("two", [success])
            chain = book.CompositeToolChain(
                "chain", "", [first, second], {"two": {"file": "one_output.path"}}
            )
            self.assertTrue(asyncio.run(chain.call({"q": 1})).success)
            self.assertEqual((first.received, second.received), ([{"q": 1}], [{"file": "/tmp/x"}]))
            chain.input_mapping = {"two": {"file": "one_output.missing"}}
            self.assertEqual(asyncio.run(chain.call({"q": 1})).error_type, "ValidationError")
            chain.tools = [first, refused]
            self.assertFalse(chain.check_permissions(None))

    def test_skill_and_tool_loading_respect_their_order(self):
        for book in self.both("5.4"):
            roots = {}
            for source in (book.SkillSource.EXTRA, book.SkillSource.WORKSPACE):
                root = Path(self.temp) / source.name
                (root / "deploy").mkdir(parents=True, exist_ok=True)
                (root / "deploy" / "SKILL.md").write_text(source.name)
                roots[source] = [root]
            self.assertEqual(book.SkillLoader(roots).load()["deploy"].read_text(), "WORKSPACE")

            loader = book.ToolLoader()
            loader.loaded_tools["database_query"] = cached = object()
            self.assertIsNone(loader.load_tool_on_demand("database_query", {}))
            found = loader.load_tool_on_demand("database_query", {"task_domain": "data"})
            self.assertIs(found, cached)


class MemoryStoreStub:
    """Versioned store that can inject a competing write before a compare-and-swap."""

    def __init__(self, *contents):
        self.versions = [{"version": i, "content": c} for i, c in enumerate(contents, 1)]
        self.race = None

    def read(self, _memory_id):
        return self.versions[-1]

    def read_version(self, _memory_id, version):
        return self.versions[version - 1]

    def compare_and_swap(self, _memory_id, version, record):
        if self.race is not None:
            content, self.race = self.race, None
            self.versions.append({"version": version + 1, "content": content})
        if self.versions[-1]["version"] != version:
            return False
        self.versions.append(record)
        return True


class MemoryWriteTests(BookExampleTestCase):
    def test_merge_keeps_added_and_deleted_lines(self):
        cases = [
            ("a", "a", "a\nb", "a\nb"),
            ("a", "a\nb", "a", "a\nb"),
            ("a\nb\nc", "a\nc", "a\nb\nc\nd", "a\nc\nd"),
            ("a\nb\nc", "x\na\nb\nc", "a\nb\nc\ny", "x\na\nb\nc\ny"),
            ("a\nb", "a\nB", "a\nB", "a\nB"),
            ("a\nb", "", "a\nb", ""),
        ]
        for book in self.both("6.2"):
            for base, current, new, merged in cases:
                self.assertEqual(book.merge_versions(base, current, new), (merged, False))
            text, conflict = book.merge_versions("a\nb", "a\nX", "a\nY")
            self.assertTrue(conflict)
            self.assertTrue({"X", "Y"} <= set(text.split("\n")))

    def test_write_saves_clean_merges_and_never_saves_conflicts(self):
        for book in self.both("6.2"):

            def write(store, content, expected):
                return book.write_memory_atomic(store, "m", content, expected, "session")

            store = MemoryStoreStub("a")
            self.assertEqual(write(store, "a\nb", 1).status.value, "written")
            self.assertEqual(store.versions[-1]["content"], "a\nb")

            store = MemoryStoreStub("a\nb\nc", "x\na\nb\nc")
            result = write(store, "a\nb\nc\ny", 1)
            self.assertEqual((result.status.value, result.version), ("merged", 3))
            self.assertEqual(store.versions[-1]["content"], "x\na\nb\nc\ny")

            store = MemoryStoreStub("a", "b")
            self.assertEqual(write(store, "c", 1).status.value, "conflict")
            self.assertEqual(len(store.versions), 2)

            store = MemoryStoreStub("a\nb\nc")
            store.race = "x\na\nb\nc"
            self.assertEqual(write(store, "a\nb\nc\ny", 1).status.value, "merged")
            self.assertEqual(store.versions[-1]["content"], "x\na\nb\nc\ny")

    def test_hybrid_search_ranks_entries_found_by_both_searches_first(self):
        stubs = {
            "embed": lambda _query: 1.0,
            "cosine_similarity": lambda query, stored: query * stored,
        }
        for book in self.both("6.2", **stubs):
            memories = {"k": "retry policy", "b": "retry", "v": "backoff"}
            found = book.hybrid_search("retry policy", memories, {"v": 0.9, "b": 0.8})
            self.assertEqual(found, ["retry", "retry policy", "backoff"])


class ContextAssemblyTests(BookExampleTestCase):
    def test_a_failed_source_does_not_shift_the_others(self):
        class Manager:
            async def search_user_profile(self, _query):
                raise ConnectionError("down")

            async def search_project_context(self, _query):
                return "milestone 3"

        for book in self.both("6.3"):
            requirement = book.ContextRequirement(
                needs_user_profile=True, needs_project_context=True
            )
            with self.assertLogs("book_example", "WARNING"):
                found = asyncio.run(book.search_memory_sources(requirement, "q", Manager()))
            self.assertIsNone(found.user_profile)
            self.assertEqual(found.project_context, "milestone 3")

            text = book.assemble_context("hi", found, "rules", token_budget=1000)
            self.assertIn("milestone 3", text)
            with self.assertRaises(ValueError):
                book.assemble_context("hi", found, "rules " * 1000, token_budget=100)


class ConsolidationTests(BookExampleTestCase):
    def consolidation(self, saved, fail=False):
        async def as_is(value, *_):
            return value

        async def topics(_summary):
            return []

        async def relevance(*_):
            return 1.0

        async def save(memory):
            if fail:
                raise OSError("disk full")
            saved.append(memory)

        def nothing(_message):
            return []

        return self.both(
            "6.4",
            extract_summary=as_is,
            identify_topics=topics,
            assess_relevance=relevance,
            extract_user_preferences=lambda m: [{"key": "tone", "value": m}],
            extract_project_updates=lambda m: [
                {"category": "api", "items": [{"content": m, "date": datetime.now()}]}
            ],
            extract_lessons=lambda m: [f"lesson {m}"],
            extract_decisions=nothing,
            extract_errors=nothing,
            extract_keywords=str.split,
            deduplicate_profiles=lambda items: items,
            compress_references=lambda items, max_lines: items,
            save_memory_md_atomic=save,
        )

    def state(self, book):
        return book.ConsolidationState(
            last_consolidation=datetime.now() - timedelta(days=2),
            current_project="p",
            memory_md={
                "user_profile": [{"key": "tone", "value": "old"}],
                "project_context": {},
                "learning": [],
                "references": [],
            },
            recent_conversations=["m1"],
        )

    def test_consolidation_saves_every_category_and_resets_the_gates(self):
        saved = []
        for book in self.consolidation(saved):
            state = self.state(book)
            self.assertTrue(asyncio.run(book.autoDream_consolidation(state)))
            memory = saved.pop()
            self.assertEqual(memory["user_profile"], [{"key": "tone", "value": "m1"}])
            self.assertEqual(memory["project_context"]["api"][0]["content"], "m1")
            self.assertEqual([i["content"] for i in memory["learning"]], ["lesson m1"])
            self.assertEqual(state.recent_conversations, [])
            self.assertFalse(book.should_consolidate(state))

            index = book.KeywordIndex()
            index.add_entry("m", "old text")
            index.add_entry("m", "new text")
            self.assertEqual((index.search("old"), index.search("new")), (set(), {"m"}))
            index.remove("m")
            self.assertEqual(index.search("text"), set())

    def test_failed_save_leaves_the_state_unchanged(self):
        for book in self.consolidation([], fail=True):
            state = self.state(book)
            with self.assertLogs("book_example", "ERROR"):
                self.assertFalse(asyncio.run(book.autoDream_consolidation(state)))
            self.assertEqual(state.memory_md["user_profile"][0]["value"], "old")
            self.assertEqual(state.recent_conversations, ["m1"])
            self.assertTrue(book.should_consolidate(state))

    def test_pipeline_persists_every_kind_of_fact(self):
        class Store:
            saved = None

            async def load(self, _workflow):
                return {}

            async def append_log(self, *_):
                pass

            async def save(self, _workflow, memory):
                self.saved = memory

        class Index:
            async def deduplicate(self, items, similarity_threshold):
                return items

            async def filter_relevant(self, items, _workflow, relevance_threshold):
                return items

            async def sync(self, *_):
                pass

        class LLM:
            async def analyze(self, _prompt):
                return {"goals": ["g"], "new_patterns": ["p"]}

        hnswlib = types.ModuleType("hnswlib")
        with unittest.mock.patch.dict(sys.modules, hnswlib=hnswlib):
            for book in self.both("6.1"):
                store = Store()
                extractor = SimpleNamespace(preference=str.upper, outcome=str.title)
                pipeline = book.MemoryConsolidationPipeline(LLM(), extractor, store, Index())
                history = [
                    {"role": "user", "content": "short"},
                    {"role": "assistant", "content": "shipped"},
                ]
                asyncio.run(pipeline.consolidate("w", history))
                self.assertEqual(store.saved["user_preferences"], ["SHORT"])
                self.assertEqual(store.saved["task_outcomes"], ["Shipped"])
                self.assertEqual(store.saved["system_patterns"], ["p"])

                cache = book.SessionMemoryCache(
                    f"{tempfile.mkdtemp(dir=self.temp)}/new/c.jsonl", max_sessions=2
                )
                self.assertEqual(cache.get_recent_sessions("w"), [])
                for number in range(3):
                    cache.record_session_summary("w", {"user_input": str(number)})
                inputs = [s["user_input"] for s in cache.get_recent_sessions("w")]
                self.assertEqual(inputs, ["1", "2"])


if __name__ == "__main__":
    unittest.main()
