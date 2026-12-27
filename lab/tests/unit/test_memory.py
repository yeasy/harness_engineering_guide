"""
Tests for mini_harness.memory module:
- storage.py: MemoryEntry, MemoryStore
- context.py: MemoryRequirement, ContextAssembler
- consolidation.py: ConsolidationState, ConsolidationEngine
"""

import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from mini_harness.memory.consolidation import ConsolidationEngine, ConsolidationState
from mini_harness.memory.context import ContextAssembler, MemoryRequirement
from mini_harness.memory.storage import MemoryEntry, MemoryStore

# ============ MemoryEntry Tests ============


class TestMemoryEntry:
    def test_creation(self):
        entry = MemoryEntry(
            memory_id="mem-001",
            content="Test memory content",
            memory_type="episodic",
            tags=["test", "unit"],
        )
        assert entry.id == "mem-001"
        assert entry.content == "Test memory content"
        assert entry.type == "episodic"
        assert "test" in entry.tags
        assert entry.confidence == 1.0
        assert entry.version == 1

    def test_default_values(self):
        entry = MemoryEntry(memory_id="mem-002", content="bare")
        assert entry.type == "episodic"
        assert entry.tags == []
        assert entry.confidence == 1.0
        assert entry.expiry is None
        assert entry.modified_by == "system"

    def test_to_markdown(self):
        entry = MemoryEntry(
            memory_id="mem-003",
            content="Markdown test",
            memory_type="user",
            tags=["style"],
            confidence=0.9,
        )
        md = entry.to_markdown()
        assert "---" in md
        assert "type: user" in md
        assert "confidence: 0.9" in md
        assert "Markdown test" in md

    def test_from_markdown_basic(self):
        md = """---
type: project
version: 2
created_at: 2025-01-01T00:00:00
last_modified: 2025-01-02T00:00:00
modified_by: user
confidence: 0.85
expiry: never
tags: ["important"]
---

This is the content."""

        entry = MemoryEntry.from_markdown(md, "mem-004")
        assert entry.id == "mem-004"
        assert entry.type == "project"
        assert entry.version == 2
        assert entry.confidence == 0.85
        assert "This is the content." in entry.content

    def test_from_markdown_no_frontmatter(self):
        entry = MemoryEntry.from_markdown("Just plain text", "mem-005")
        assert entry.id == "mem-005"
        assert entry.content == "Just plain text"
        assert entry.type == "episodic"

    def test_roundtrip_markdown(self):
        original = MemoryEntry(
            memory_id="mem-006",
            content="Roundtrip test content",
            memory_type="feedback",
            tags=["round", "trip"],
            confidence=0.75,
        )
        md = original.to_markdown()
        restored = MemoryEntry.from_markdown(md, "mem-006")

        assert restored.type == original.type
        assert restored.content == original.content
        assert restored.confidence == original.confidence

    def test_with_expiry(self):
        expiry = datetime.now() + timedelta(days=7)
        entry = MemoryEntry(memory_id="mem-007", content="Expiring memory", expiry=expiry)
        assert entry.expiry == expiry
        md = entry.to_markdown()
        assert "expiry:" in md
        assert "never" not in md


# ============ MemoryStore Tests ============


class TestMemoryStore:
    @pytest.mark.asyncio
    async def test_save_and_load(self, tmp_dir):
        store = MemoryStore(tmp_dir)
        entry = MemoryEntry(
            memory_id="test-save", content="Saved content", memory_type="episodic", tags=["test"]
        )
        result = await store.save(entry)
        assert result is True

    @pytest.mark.asyncio
    async def test_rejects_sensitive_memory_content(self, tmp_dir):
        store = MemoryStore(tmp_dir)
        entry = MemoryEntry(
            memory_id="secret",
            content="OPENAI_API_KEY=sk-test-secret and user@example.com",
            memory_type="user",
        )

        result = await store.save(entry)

        assert result is False
        assert not list((store.types_dir / "user").glob("*"))

    @pytest.mark.asyncio
    async def test_load_nonexistent(self, tmp_dir):
        store = MemoryStore(tmp_dir)
        loaded = await store.load("nonexistent", "episodic")
        assert loaded is None

    @pytest.mark.asyncio
    async def test_list_by_type(self, tmp_dir):
        store = MemoryStore(tmp_dir)

        for i in range(3):
            entry = MemoryEntry(f"proj-{i}", f"Project {i}", memory_type="project")
            await store.save(entry)

        projects = await store.list_by_type("project")
        assert len(projects) == 3
        assert "proj-0" in projects

    @pytest.mark.asyncio
    async def test_list_empty_type(self, tmp_dir):
        store = MemoryStore(tmp_dir)
        items = await store.list_by_type("reference")
        assert items == []

    @pytest.mark.asyncio
    async def test_delete(self, tmp_dir):
        store = MemoryStore(tmp_dir)
        entry = MemoryEntry("del-me", "Delete this", memory_type="episodic")
        await store.save(entry)

        result = await store.delete("del-me", "episodic")
        assert result is True

        loaded = await store.load("del-me", "episodic")
        assert loaded is None

    @pytest.mark.asyncio
    async def test_delete_nonexistent(self, tmp_dir):
        store = MemoryStore(tmp_dir)
        result = await store.delete("ghost", "episodic")
        assert result is True  # Should not error

    @pytest.mark.asyncio
    async def test_search_by_tag(self, tmp_dir):
        store = MemoryStore(tmp_dir)
        await store.save(MemoryEntry("tagged-1", "Content 1", tags=["important"]))
        await store.save(MemoryEntry("tagged-2", "Content 2", tags=["important", "urgent"]))
        await store.save(MemoryEntry("tagged-3", "Content 3", tags=["normal"]))

        results = await store.search_by_tag("important")
        assert len(results) == 2
        ids = [r.id for r in results]
        assert "tagged-1" in ids
        assert "tagged-2" in ids

    @pytest.mark.asyncio
    async def test_cleanup_expired(self, tmp_dir):
        store = MemoryStore(tmp_dir)

        # Create an expired entry
        expired = MemoryEntry(
            "expired-1", "Expired content", expiry=datetime.now() - timedelta(days=1)
        )
        await store.save(expired)

        # Create a non-expired entry
        valid = MemoryEntry("valid-1", "Valid content", expiry=datetime.now() + timedelta(days=7))
        await store.save(valid)

        count = await store.cleanup_expired()
        assert count >= 1

        # Expired should be gone
        assert await store.load("expired-1", "episodic") is None
        # Valid should still exist
        assert await store.load("valid-1", "episodic") is not None

    @pytest.mark.asyncio
    async def test_type_directories_created(self, tmp_dir):
        store = MemoryStore(tmp_dir)
        expected_types = ["user", "feedback", "project", "reference", "episodic"]
        for t in expected_types:
            assert os.path.isdir(os.path.join(tmp_dir, "by_type", t))

    @pytest.mark.asyncio
    async def test_version_backup(self, tmp_dir):
        store = MemoryStore(tmp_dir)
        entry = MemoryEntry("versioned", "Version 1", memory_type="project")
        await store.save(entry)

        # Update content
        entry.content = "Version 2"
        entry.version = 2
        await store.save(entry)

        # Check backup exists
        bak_path = os.path.join(tmp_dir, "by_type", "project", "versioned.bak")
        assert os.path.exists(bak_path)

    @pytest.mark.asyncio
    async def test_update_refreshes_time_and_version(self, tmp_dir):
        store = MemoryStore(tmp_dir)
        for day in range(1, 7):
            entry = MemoryEntry(f"f{day}", f"feedback-{day}", memory_type="feedback", tags=["t"])
            entry.created_at = entry.last_modified = datetime(2025, 1, day)
            assert await store.save(entry)

        # save 用于导入时保留原有时间和版本号
        imported = await store.load("f1", "feedback")
        assert (imported.last_modified, imported.version) == (datetime(2025, 1, 1), 1)

        assert await store.update("f1", "corrected", memory_type="feedback")

        updated = await store.load("f1", "feedback")
        assert updated.last_modified > datetime(2025, 1, 6)
        assert (updated.created_at, updated.version, updated.tags) == (
            datetime(2025, 1, 1),
            2,
            ["t"],
        )
        recent = (await ContextAssembler(store)._gather_feedback()).split("\n\n")[1:]
        assert recent == ["corrected", "feedback-6", "feedback-5", "feedback-4", "feedback-3"]

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "content", ["old", "---\nversion: 3\n---\nold", "notes\n---\ntype: episodic\n---\nold"]
    )
    async def test_update_defaults_to_directory_type(self, tmp_dir, content):
        store = MemoryStore(tmp_dir)
        assert await store.save(MemoryEntry("f1", "keep"))
        path = Path(tmp_dir) / "by_type" / "feedback" / "f1.md"
        path.write_text(content, encoding="utf-8")
        assert await store.update("f1", "new", "feedback")
        assert (await store.load("f1", "feedback")).content == "new"
        assert (await store.load("f1", "episodic")).content == "keep"

    @pytest.mark.asyncio
    async def test_conflicting_type_cannot_redirect_an_update(self, tmp_dir):
        store = MemoryStore(tmp_dir)
        assert await store.save(MemoryEntry("f1", "keep"))
        path = Path(tmp_dir) / "by_type" / "feedback" / "f1.md"
        content = "---\ntype: episodic\n---\nold"
        path.write_text(content, encoding="utf-8")
        assert not await store.update("f1", "new", "feedback")
        assert path.read_text(encoding="utf-8") == content
        assert (await store.load("f1", "episodic")).content == "keep"

    @pytest.mark.asyncio
    async def test_update_missing_or_rejected(self, tmp_dir):
        store = MemoryStore(tmp_dir)
        assert await store.update("absent", "x", memory_type="feedback") is False
        assert await store.load("absent", "feedback") is None

        assert await store.save(MemoryEntry("kept", "old", memory_type="feedback"))
        assert await store.update("kept", "api_key=sk-" + "a" * 40, "feedback") is False
        kept = await store.load("kept", "feedback")
        assert (kept.content, kept.version) == ("old", 1)


# ============ MemoryRequirement Tests ============


class TestMemoryRequirement:
    def test_defaults(self):
        req = MemoryRequirement()
        assert req.needs_user_profile is False
        assert req.needs_project_context is False
        assert req.needs_recent_history is False
        assert req.needs_references is False
        assert req.needs_feedback is False


# ============ ContextAssembler Tests ============


class TestContextAssembler:
    @pytest.mark.asyncio
    async def test_context_budget_includes_separators(self, tmp_dir):
        store = MemoryStore(tmp_dir)
        assert await store.save(MemoryEntry("u", "A" * 7, memory_type="user"))
        assert await store.save(MemoryEntry("p", "B" * 4, memory_type="project"))
        assembler = ContextAssembler(store, token_budget=12)
        small = await assembler.assemble("project style")
        assert assembler._estimate_tokens(small) <= 12
        assert "User Profile" in small and "Project Context" not in small
        assembler.token_budget = 13
        full = await assembler.assemble("project style")
        assert assembler._estimate_tokens(full) == 13
        assert "User Profile" in full and "Project Context" in full

    @pytest.mark.asyncio
    async def test_recent_entries_use_memory_timestamps(self, tmp_dir, monkeypatch):
        store = MemoryStore(tmp_dir)
        assembler = ContextAssembler(store)
        ids = {}
        for kind in ("episodic", "feedback"):
            ids[kind] = []
            for day in range(1, 13):
                entry = MemoryEntry(f"entry-{13-day}", f"day-{day}", kind)
                entry.last_modified = datetime(2025, 1, day)
                assert await store.save(entry)
                ids[kind].append(entry.id)

        async def listed(kind):
            return ids[kind][::-1] if kind == "episodic" else ids[kind]

        monkeypatch.setattr(store, "list_by_type", listed)
        latest = [f"day-{day}" for day in range(12, 0, -1)]
        history = await assembler._gather_recent_history()
        feedback = await assembler._gather_feedback()
        assert history.split("\n\n")[1:] == latest[:10]
        assert feedback.split("\n\n")[1:] == latest[:5]

    @pytest.mark.asyncio
    async def test_analyze_query_user_profile(self, tmp_dir):
        store = MemoryStore(tmp_dir)
        assembler = ContextAssembler(store)
        req = await assembler.analyze_query("What do I prefer for coding style?")
        assert req.needs_user_profile is True

    @pytest.mark.asyncio
    async def test_analyze_query_project(self, tmp_dir):
        store = MemoryStore(tmp_dir)
        assembler = ContextAssembler(store)
        req = await assembler.analyze_query("What's the project status?")
        assert req.needs_project_context is True

    @pytest.mark.asyncio
    async def test_analyze_query_history(self, tmp_dir):
        store = MemoryStore(tmp_dir)
        assembler = ContextAssembler(store)
        req = await assembler.analyze_query("Do you remember what we discussed before?")
        assert req.needs_recent_history is True

    @pytest.mark.asyncio
    async def test_analyze_query_references(self, tmp_dir):
        store = MemoryStore(tmp_dir)
        assembler = ContextAssembler(store)
        req = await assembler.analyze_query("Show me an example of how to use it")
        assert req.needs_references is True

    @pytest.mark.asyncio
    async def test_analyze_query_feedback(self, tmp_dir):
        store = MemoryStore(tmp_dir)
        assembler = ContextAssembler(store)
        req = await assembler.analyze_query("Was the last one approved or rejected?")
        assert req.needs_feedback is True

    @pytest.mark.asyncio
    async def test_analyze_query_default_user_profile(self, tmp_dir):
        store = MemoryStore(tmp_dir)
        assembler = ContextAssembler(store)
        req = await assembler.analyze_query("Hello there")
        assert req.needs_user_profile is True

    @pytest.mark.asyncio
    async def test_assemble_empty_store(self, tmp_dir):
        store = MemoryStore(tmp_dir)
        assembler = ContextAssembler(store)
        result = await assembler.assemble("Tell me about the project status")
        # No data in store, should return empty or minimal
        assert isinstance(result, str)

    @pytest.mark.asyncio
    async def test_assemble_with_data(self, tmp_dir):
        store = MemoryStore(tmp_dir)

        # Add some user profile data
        await store.save(MemoryEntry("profile-1", "User prefers Python.", memory_type="user"))
        await store.save(MemoryEntry("proj-1", "Working on MiniHarness.", memory_type="project"))

        assembler = ContextAssembler(store)
        result = await assembler.assemble("What's the project status?")
        assert "Working on MiniHarness" in result

    @pytest.mark.asyncio
    async def test_token_budget(self, tmp_dir):
        store = MemoryStore(tmp_dir)
        assembler = ContextAssembler(store, token_budget=10)  # Very small budget

        # Add large content
        await store.save(MemoryEntry("big", "A " * 1000, memory_type="user"))

        result = await assembler.assemble("What do I prefer?")
        # Token estimator is rough, but assembler should respect budget
        assert isinstance(result, str)

    def test_estimate_tokens(self, tmp_dir):
        store = MemoryStore(tmp_dir)
        assembler = ContextAssembler(store)
        tokens = assembler._estimate_tokens("Hello world this is a test sentence")
        assert tokens == 9  # 35 bytes / 4, rounded up
        # Chinese has no spaces, so a word count would report 1
        assert assembler._estimate_tokens("患者空腹血糖升高" * 100) == 600

    @pytest.mark.asyncio
    async def test_assemble_with_recent_history(self, tmp_dir):
        """Test that needs_recent_history is properly handled in assemble()"""
        store = MemoryStore(tmp_dir)

        # Add some episodic history
        await store.save(MemoryEntry("hist-1", "We discussed the API design.", memory_type="episodic"))
        await store.save(MemoryEntry("hist-2", "Decided to use REST endpoints.", memory_type="episodic"))

        assembler = ContextAssembler(store)
        # Query that triggers needs_recent_history
        result = await assembler.assemble("What did we discuss before?")

        # The result should contain the recent history
        assert "Recent History" in result
        assert "API design" in result or "REST endpoints" in result

    @pytest.mark.asyncio
    async def test_gather_recent_history(self, tmp_dir):
        """Test _gather_recent_history method directly"""
        store = MemoryStore(tmp_dir)
        assembler = ContextAssembler(store)

        # No history yet
        result = await assembler._gather_recent_history()
        assert result == ""

        # Add some episodic entries
        await store.save(MemoryEntry("h1", "First memory", memory_type="episodic"))
        await store.save(MemoryEntry("h2", "Second memory", memory_type="episodic"))

        result = await assembler._gather_recent_history()
        assert "Recent History" in result
        assert "First memory" in result
        assert "Second memory" in result


# ============ ConsolidationEngine Tests ============


class TestConsolidationState:
    def test_defaults(self):
        state = ConsolidationState()
        assert state.last_consolidation is None
        assert state.sessions_since_consolidation == 0
        assert state.total_sessions == 0


class TestConsolidationEngine:
    @pytest.mark.asyncio
    async def test_should_consolidate_time_gate(self, tmp_dir):
        store = MemoryStore(tmp_dir)
        engine = ConsolidationEngine(store)
        # Default state has last_consolidation = now - 1 day, so time_gate = True
        assert engine.should_consolidate() is True

    @pytest.mark.asyncio
    async def test_should_consolidate_session_gate(self, tmp_dir):
        store = MemoryStore(tmp_dir)
        engine = ConsolidationEngine(store)
        engine.state.last_consolidation = datetime.now()  # Reset time gate
        engine.state.sessions_since_consolidation = 5
        assert engine.should_consolidate() is True

    @pytest.mark.asyncio
    async def test_should_not_consolidate(self, tmp_dir):
        store = MemoryStore(tmp_dir)
        engine = ConsolidationEngine(store)
        engine.state.last_consolidation = datetime.now()  # Recent
        engine.state.sessions_since_consolidation = 2  # Below threshold
        assert engine.should_consolidate() is False

    @pytest.mark.asyncio
    async def test_orient_phase(self, tmp_dir):
        store = MemoryStore(tmp_dir)
        engine = ConsolidationEngine(store)
        messages = [
            "I found a bug in the login page",
            "Fixed the error in authentication",
            "Added a new feature for search",
        ]
        result = await engine.orient_phase(messages)
        assert "summary" in result
        assert "topics" in result
        assert isinstance(result["topics"], list)

    @pytest.mark.asyncio
    async def test_orient_phase_detects_topics(self, tmp_dir):
        store = MemoryStore(tmp_dir)
        engine = ConsolidationEngine(store)
        messages = ["There is a bug in the code", "We need to add a new feature"]
        result = await engine.orient_phase(messages)
        assert "issues" in result["topics"]
        assert "features" in result["topics"]

    @pytest.mark.asyncio
    async def test_gather_phase(self, tmp_dir):
        store = MemoryStore(tmp_dir)
        engine = ConsolidationEngine(store)
        messages = [
            "I prefer dark mode",
            "We completed the login feature",
            "I learned that caching improves performance",
            "We decided to use PostgreSQL",
        ]
        gathered = await engine.gather_phase(messages, {})
        assert len(gathered["user_preferences"]) > 0
        assert len(gathered["project_updates"]) > 0
        assert len(gathered["learned_lessons"]) > 0
        assert len(gathered["decisions"]) > 0

    @pytest.mark.asyncio
    async def test_consolidate_phase(self, tmp_dir):
        store = MemoryStore(tmp_dir)
        engine = ConsolidationEngine(store)
        gathered = {
            "user_preferences": ["Prefers TypeScript"],
            "project_updates": ["Completed API design"],
            "learned_lessons": ["Discovered caching helps"],
            "decisions": [],
        }
        result = await engine.consolidate_phase(gathered)
        assert result is True

        # Check memories were saved
        users = await store.list_by_type("user")
        assert len(users) > 0
        projects = await store.list_by_type("project")
        assert len(projects) > 0

    @pytest.mark.asyncio
    async def test_prune_phase(self, tmp_dir):
        store = MemoryStore(tmp_dir)
        engine = ConsolidationEngine(store)

        # Add expired memory
        expired = MemoryEntry("old-mem", "Old content", expiry=datetime.now() - timedelta(days=1))
        await store.save(expired)

        pruned = await engine.prune_phase()
        assert pruned >= 1

    @pytest.mark.asyncio
    async def test_full_consolidate(self, tmp_dir):
        store = MemoryStore(tmp_dir)
        engine = ConsolidationEngine(store)

        messages = [
            "I prefer Python over JavaScript",
            "We completed the database migration",
            "I learned that async improves throughput",
            "We decided on microservices architecture",
        ]

        result = await engine.consolidate(messages)
        assert result is True
        assert engine.state.sessions_since_consolidation == 0

    @pytest.mark.asyncio
    async def test_consolidate_skipped_when_not_needed(self, tmp_dir):
        store = MemoryStore(tmp_dir)
        engine = ConsolidationEngine(store)
        engine.state.last_consolidation = datetime.now()
        engine.state.sessions_since_consolidation = 0

        result = await engine.consolidate(["some message"])
        assert result is False


# ============ Regression Tests ============


@pytest.mark.asyncio
@pytest.mark.parametrize("memory_id", ["../../../escaped", "/tmp/escaped", "..", "", "a\\b"])
async def test_memory_id_cannot_leave_the_store(tmp_path, memory_id):
    store = MemoryStore(str(tmp_path / "store"))
    assert await store.save(MemoryEntry(memory_id, "x", memory_type="user")) is False
    assert list(tmp_path.rglob("*.md")) == []


@pytest.mark.asyncio
async def test_failed_write_keeps_the_previous_memory(tmp_dir, monkeypatch):
    store = MemoryStore(tmp_dir)
    await store.save(MemoryEntry("m", "old", memory_type="user"))

    def disk_full(self, *args, **kwargs):
        raise OSError("disk full")

    monkeypatch.setattr(Path, "write_text", disk_full)
    assert await store.save(MemoryEntry("m", "new", memory_type="user")) is False
    entry = await store.load("m", "user")
    assert entry is not None and entry.content == "old"


@pytest.mark.asyncio
async def test_cleanup_accepts_timezone_aware_expiry(tmp_dir):
    store = MemoryStore(tmp_dir)
    now = datetime.now(timezone.utc)
    await store.save(MemoryEntry("past", "x", expiry=now - timedelta(days=1)))
    await store.save(MemoryEntry("future", "x", expiry=now + timedelta(days=1)))
    assert await store.cleanup_expired() == 1
    assert await store.list_by_type("episodic") == ["future"]


@pytest.mark.asyncio
async def test_failed_save_keeps_state_and_retry_creates_no_duplicates(tmp_dir, monkeypatch):
    store = MemoryStore(tmp_dir)
    engine = ConsolidationEngine(store)
    engine.state.sessions_since_consolidation = 7
    messages = ["I prefer tabs", "We decided on PostgreSQL"]
    save = store.save

    async def reject_decisions(entry):
        return False if "decision" in entry.tags else await save(entry)

    monkeypatch.setattr(store, "save", reject_decisions)
    assert await engine.consolidate(messages) is False
    assert engine.state.sessions_since_consolidation == 7

    monkeypatch.setattr(store, "save", save)
    assert await engine.consolidate(messages) is True
    assert engine.state.sessions_since_consolidation == 0
    assert len(await store.list_by_type("user")) == 1
    assert [entry.content for entry in await store.search_by_tag("decision")] == [messages[1]]


@pytest.mark.asyncio
async def test_forced_consolidation_ignores_gates(tmp_dir):
    engine = ConsolidationEngine(MemoryStore(tmp_dir))
    engine.state.last_consolidation = datetime.now()
    assert await engine.consolidate(["I prefer tabs"]) is False
    assert await engine.consolidate(["I prefer tabs"], force=True) is True


@pytest.mark.asyncio
async def test_sensitive_message_does_not_block_consolidation(tmp_dir):
    engine = ConsolidationEngine(MemoryStore(tmp_dir))
    messages = ["I prefer mail to user@example.com", "I prefer tabs"]
    gathered = await engine.gather_phase(messages, {})
    assert gathered["user_preferences"] == ["I prefer tabs"]
