## Chapter Summary

**The memory system determines what information survives across sessions, and context assembly determines which of it each request uses.**

- **Layered architecture (6.1)**: Working memory is the current context window. Short-term memory caches recent session summaries. Long-term memory consists of structured files, a vector index, and logs. Save the consolidation time and session count to disk, or the thresholds will rarely be reached after restarts.
- **Writable memory (6.2)**: Front matter records the type, version, confidence, and expiration date. Each write checks the version number for conflicts. Changes that do not overlap go through a three-way merge. When they overlap, nothing is written and the caller resolves the conflict. Retrieval combines keywords and vectors and limits the number of results.
- **Context assembly (6.3)**: Decide which sources are needed, search them in parallel, and fill the budget in priority order without truncating the system prompt or user message. `SYSTEM_PROMPT_DYNAMIC_BOUNDARY` only defines what is cached and does not reserve space.
- **Memory consolidation (6.4)**: Run the Orient, Gather, Consolidate, and Prune phases in order, and update state only after a successful save. Repeated consolidation can drop conditions of applicability, so store raw records separately from derived rules.
- **MiniHarness implementation (6.5)**: Memories are stored as Markdown files, keyword rules select sources, and a time gate or session gate starts consolidation. The runnable code is in `lab/mini_harness/memory/`.

| Aspect | Claude Code | OpenClaw | Example in This Book |
|------|------|------|------|
| Long-term memory | CLAUDE.md and auto memory | `MEMORY.md` and daily notes | Structured files, vector index, and logs |
| When consolidation runs | After 24 hours and at least 5 sessions, with a file lock to prevent concurrent runs | Flush before compaction | When the time, session count, or an explicit request meets its condition |

To judge whether a consolidation strategy works, compare task results with no memory, with raw records only, and with consolidated memory. The next chapter covers model integration and output governance.
