# Chapter 6: The Memory and Context Subsystem

## Introduction

Without persistent memory, an agent starts each conversation from scratch. A well-designed memory system helps it

- retain user preferences and background information,
- stay consistent across sessions,
- learn from past experience, and
- compress long conversations without simply discarding earlier turns.

This chapter examines how a harness manages memory and compares the approaches used by Claude Code and OpenClaw.

## Core Design Questions

1. **Layered architecture**: How should the system divide memory into working memory (the current session), short-term memory (across sessions), and long-term memory (persistent storage)?
2. **Writable memory**: Agents must be able to update and create memories as well as read them.
3. **Context assembly**: How can the system assemble a complete context from memories drawn from multiple sources?
4. **Consolidation mechanism**: When should a long conversation trigger memory consolidation (compression or cleanup)?

## Two Reference Systems

**Claude Code's three-layer model**:

- Conversation history: All messages in the current session
- CLAUDE.md: User feedback, project information, and reference materials
- Automated consolidation pipeline: autoDream uses three gates to trigger four stages of consolidation (Orient → Gather → Consolidate → Prune). See Section 6.4 for details. The feature exists but is absent from the official documentation.

**OpenClaw's two-layer model**:

- MEMORY.md: Permanent memory (key facts, lessons learned, and history)
- Daily logs: Detailed records of the current session
- Semantic retrieval with memory_search: Finds relevant historical information
- Automatic flushing: Writes key facts to disk before compression (the example in this book triggers a flush at 70% context utilization)

## Chapter Outline

- 6.1: Layered Memory Architecture
- 6.2: Writable Memory
- 6.3: Context Assembly Engine
- 6.4: Memory Consolidation and Compression
- 6.5: Implementing Memory in MiniHarness
- Chapter Summary
