# Harness Engineering Guide

Design an agent’s runtime, tools, memory, and security mechanisms, and build MiniHarness step by step in Python.

**[Read online](https://baohua.ai/books/harness_engineering_guide/en/)** · [Chinese edition](https://baohua.ai/books/harness_engineering_guide/) · [GitBook (Chinese)](https://yeasy.gitbook.io/harness_engineering_guide/di-yi-bu-fen-harness-gong-cheng-ji-chu/01_harness_intro)

[Contents on GitHub](https://github.com/yeasy/harness_engineering_guide/blob/main/en/SUMMARY.md) · [Download PDF](https://github.com/yeasy/harness_engineering_guide/releases/download/preview-pdf/harness_engineering_guide-en.pdf)

<a href="https://baohua.ai/"><img src="cover.png" width="210" alt="Harness Engineering Guide cover"></a>

## About This Book

A capable model is essential to an agent. **The surrounding software, or harness, determines how reliably the agent can put that capability to work.**

Harness engineering has drawn growing attention as more teams deploy agents. With similarly capable models, differences in production performance often come down to how teams build the systems around them.

This book uses a simple shorthand: **Agent = LLM + Harness**. The language model reasons about the task. The harness executes actions, maintains memory, and enforces safeguards. To move from prototype to production, an agent needs ways to verify results, retry failed operations, manage state, and recover from checkpoints. These capabilities have become a subject of study in software engineering.

The verb *harness* means to bring under control. The noun originally referred to the reins and tack a rider used to control a spirited horse. Just as a rider uses reins and tack to direct a horse’s power, an agent harness turns a language model’s reasoning capabilities into a reliable, controllable, observable production system. Its core subsystems include a runtime engine, a tool layer, a memory subsystem, an orchestration engine, a security framework, and observability infrastructure.

This book leaves the question “What is an agent?” to [The Definitive Guide to Agentic AI](https://yeasy.gitbook.io/agentic_ai_guide). [The Definitive Guide to Context Engineering for Language Models](https://yeasy.gitbook.io/context_engineering_guide) covers how to manage context, and [The Definitive Guide to Language Model Security](https://yeasy.gitbook.io/ai_security_guide) examines AI attacks and defenses in depth. This book addresses one question: **How do you design and build the engineering infrastructure that powers agents?**

## Where to Start

This book is for engineers, architects, and technical decision-makers who understand the basics of AI agents. You’ll need Python programming experience to build MiniHarness alongside the text.

- **Understand the system design** · Start with the [general reference architecture](02_architecture/2.1_reference_architecture.md) to understand each layer’s responsibilities. Then trace messages, model calls, and tool calls through the [agent loop](04_runtime/4.1_agent_loop.md).
- **Run MiniHarness locally** · Follow the [project quick start](https://github.com/yeasy/harness_engineering_guide/blob/main/lab/README.md#快速开始) to install dependencies and run the examples. Then use [Appendix D · The MiniHarness Project](appendix/miniharness_index.md) to match the chapters to the code. The [module-to-chapter mapping](https://github.com/yeasy/harness_engineering_guide/blob/main/lab/README.md#章节对照) shows where to find the implementation for each stage, so you can follow the code from the runtime engine in Chapter 4 to tool calls in Chapter 5.
- **Take a prototype into production** · Start with [Building a Production-Grade Harness](10_production/README.md). Then read [Fault Tolerance and Reliability Engineering](11_reliability/README.md), [Harness Security](12_security/README.md), and [Evaluation and Quality Assurance](13_evaluation/README.md).

<details>

<summary>Reading Paths by Role</summary>

After reading Chapters 1–3 on the fundamentals of harness engineering, choose the chapters most relevant to your work.

- **Agent platform engineers** · Read Chapters 4–7 on the core subsystems, followed by [building for production](10_production/README.md) and [reliability](11_reliability/README.md) in Chapters 10–11.
- **AI application architects** · Read Chapters 8–9 on task orchestration and MCP integration, followed by [Chapter 12 on security](12_security/README.md).
- **Full-stack developers** · Build the core MiniHarness modules in Chapters 4–7, then follow [Appendix D](appendix/miniharness_index.md) to complete integration and testing.
- **Technical decision-makers** · Read [Chapter 12 on permissions and isolation](12_security/README.md), followed by [Chapter 14 on technology trends and standardization](14_future/README.md).

</details>

## Book Structure

- **Fundamentals of Harness Engineering (Chapters 1–3)** · Define the responsibilities of a harness, establish a reference architecture and design principles, and set up the MiniHarness project scaffold in [Chapter 2](02_architecture/README.md).
- **Core Harness Subsystems (Chapters 4–7)** · Start with the [runtime engine](04_runtime/README.md), then implement tools, memory, and output controls step by step.
- **System Integration and Engineering Practices (Chapters 8–11)** · Begin with [task orchestration](08_orchestration/README.md), explore workflows and multi-agent collaboration, then integrate MCP and improve production reliability.
- **Security, Evaluation, and Evolution (Chapters 12–14)** · Start with the [security framework](12_security/README.md), design permission and isolation mechanisms, establish evaluation and testing processes, and explore future directions.

## The MiniHarness Project

Throughout the book, you’ll build **MiniHarness** from scratch, a minimal but complete agent harness written in **Python**.

Chapter 1 introduces MiniHarness, and Chapter 2 sets up the project scaffold. Each chapter builds on the previous one, adding subsystems in sequence: runtime engine → tool layer → memory subsystem → output controls → orchestration engine → MCP integration → production hardening → reliability safeguards → security layer → acceptance testing. By the end of the book, you’ll have a working harness with all the core subsystems.

## Three Reference Systems

The book draws on three representative, publicly documented production-grade systems throughout. It classifies them by their primary optimization goals. Performance-oriented agents emphasize execution efficiency and sandboxing, task-oriented agents emphasize interactive workflows, and self-directed agents emphasize background wake-ups and long-term state.

These systems change rapidly, so the main text focuses on stable architectural features. For specific product and feature names, see [Appendix C: Recommended Resources](appendix/resources.md).

<details>

<summary>Comparing Codex, Claude Code, and OpenClaw</summary>

**[OpenAI Codex](https://github.com/openai/codex)** illustrates the harness design of a **performance-oriented agent**. It uses Rust as its primary implementation language, drawing on systems programming techniques to build a high-performance, memory-safe harness. Its features include a Starlark-based execution policy engine (execpolicy) and platform-native sandboxes. On Linux, Codex prefers the first Bubblewrap executable it finds on `PATH` and falls back to its bundled `codex-resources/bwrap` if it finds none. When Bubblewrap is active, Codex also applies `PR_SET_NO_NEW_PRIVS` and seccomp network filtering. Landlock remains available as a legacy option that requires explicitly enabling `features.use_legacy_landlock`. macOS uses Seatbelt/sandbox-exec, Windows natively supports `elevated` / `unelevated` sandboxes, and WSL2 uses the same Bubblewrap path as Linux. Other features include the skills/core-skills module system, native OpenTelemetry observability (the otel module), and built-in MCP server support.

**[Claude Code](https://github.com/anthropics/claude-code)** illustrates the harness design of a **task-oriented agent**. Its architecture centers on interactive terminal sessions. It can read and write directly to a codebase, run commands, and connect to MCP. It offers permission modes including default, acceptEdits, plan, auto, dontAsk, and bypassPermissions. Publicly documented mechanisms such as skills, hooks, subagents, and memory/compact let users extend workflows.

**[OpenClaw](https://github.com/openclaw/openclaw)** illustrates the harness design of a **self-directed agent**. It supports background automation through a Gateway control plane, Heartbeat/cron triggers, and a multichannel access layer. Its harness features include the Gateway protocol, configuration-based tool permissions and execution approvals, plain-text memory files (`MEMORY.md` + `memory/YYYY-MM-DD.md`), deterministic Lobster workflows, and ClawHub, a public skills/plugins registry. For more details, see [Mastering OpenClaw](https://yeasy.gitbook.io/openclaw_guide).

These three systems illustrate how harness design trade-offs vary across use cases and technical approaches:

| Dimension | Codex (Performance-Oriented) | Claude Code (Task-Oriented) | OpenClaw (Self-Directed) |
|------|--------------------|-----------------------|--------------------|
| Core implementation | Rust | See the official release for implementation details | TypeScript/Gateway architecture |
| Triggers | Local CLI receives user instructions | Local CLI receives user instructions, and schedules, API calls, or GitHub events can trigger [cloud tasks](https://code.claude.com/docs/en/routines) | Autonomous Heartbeat wake-ups + scheduled tasks |
| Operating mode | Starts on demand and stops when done | Starts on demand and stops when done | Runs continuously in the background |
| Tool ecosystem | skills + core-skills modules + MCP | Built-in tools + MCP + skills extensions | ClawHub skills/plugins registry |
| Memory model | Session management in the state module | Publicly documented memory/compact/hooks mechanisms | `MEMORY.md` + daily memory files |
| Security model | execpolicy engine (allow/prompt/forbidden) | Mode-based permissions + configurable rules | Tool allow/deny rules + exec approval policies |
| Sandbox implementation | Platform-native sandbox (Bubblewrap + seccomp, with bundled bwrap as a fallback) | Permission modes + optional dev container/VM isolation | main runs on the host by default, and non-main can use Docker/SSH/OpenShell sandboxes |
| Multi-agent support | Hierarchical agent messaging protocol | Coordinator mode + subagents | Lobster workflow engine |
| Observability | Native OpenTelemetry integration | OpenTelemetry exports metrics and events (traces are in beta) | Daily memory logs |

</details>

## Further Reading

<details>

<summary>How This Book Fits into the Series</summary>

This book is part of the AI Engineering series and complements the other titles:

| Book | Focus | Central Question |
|------|---------|---------|
| [AI for Absolute Beginners](https://yeasy.gitbook.io/ai_beginner_guide) | Concepts | What is AI, and how do you use it? |
| [Prompt Engineering Guide for Language Models](https://yeasy.gitbook.io/prompt_engineering_guide) | Interaction | How do you communicate effectively with language models? |
| [The Definitive Guide to Context Engineering for Language Models](https://yeasy.gitbook.io/context_engineering_guide) | Techniques | How do you manage an LLM’s context? |
| [The Definitive Guide to Agentic AI](https://yeasy.gitbook.io/agentic_ai_guide) | Theory | What are the main agent paradigms, and how do agents reason, remember, and collaborate? |
| [Claude Technical Guide](https://yeasy.gitbook.io/claude_guide) | Product | How do you use the full Claude ecosystem? |
| [The Definitive Guide to Language Model Security](https://yeasy.gitbook.io/ai_security_guide) | Security | How do attacks, defenses, and compliance apply to AI systems? |
| [Language Model Principles and Architecture](https://yeasy.gitbook.io/llm_internals) | Fundamentals | How do large language models work, and how are they structured? |
| [Mastering OpenClaw](https://yeasy.gitbook.io/openclaw_guide) | Practice | How do you deploy and use OpenClaw? |
|**This book: Harness Engineering Guide**|**Infrastructure**|**How do you build the engineering systems that power agents?**|

</details>

## Feedback and Contributions

Report errors or suggest improvements through [GitHub Issues](https://github.com/yeasy/harness_engineering_guide/issues), or [submit a pull request](https://github.com/yeasy/harness_engineering_guide/pulls).

<details>

<summary>Local Development and Preview</summary>

Install [mdPress](https://github.com/yeasy/mdpress), start the local preview server from the repository root, then open `http://localhost:9000`.

```bash
brew install --cask yeasy/tap/mdpress-cli
mdpress-cli serve
```

The [default branch PDF preview](https://github.com/yeasy/harness_engineering_guide/releases/download/preview-pdf/harness_engineering_guide-en.pdf) updates with the main branch. See the releases page for official versions.

</details>

## License

This book is licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

You may share and adapt the material as long as you give credit, use it for noncommercial purposes, and distribute adaptations under the same license.
