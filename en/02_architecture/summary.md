## Chapter Summary

**A harness consists of an access layer, an orchestration layer, and an agent core layer, with security, observability, and storage spanning all three. Every tool call follows the same path of checking, execution, and recording.**

- **Reference architecture (2.1)**: Model calls, tool execution, and memory updates alternate within one loop, so they belong to the same agent core layer. Simple tasks can skip the orchestration layer.
- **Execution layer (2.2)**: The runtime engine is the sole coordinator. The tool layer and memory subsystem never call each other directly. Managed agents split the event log, the loop, and the execution environment into Session, Harness, and Sandbox, and keep credentials out of the sandbox.
- **Security and observability (2.3)**: A permission check returns allow, needs approval, or deny, and the strictest matching rule wins. Except under `APPROVE_ONCE`, an approval covers only operations with the same parameters. Once a tool has run, return its actual result even if recording fails.
- **Interfaces between layers (2.4)**: Messages, tool requests and responses, and events each have a common format. Upgrade old messages to the current version on read, and reject unknown versions.
- **MiniHarness scaffold (2.5)**: `core/` defines messages, tools, agents, and events. `tools/registry.py` registers tools and caches their schemas. The runnable code is in `lab/mini_harness/`.

| Reference System | Architectural Emphasis |
|---------|---------|
| OpenAI Codex | Constrains commands with both an execution policy and a platform-native sandbox |
| Claude Code | Handles model calls, tool execution, and context management in one loop |
| OpenClaw | Uses the Gateway as its single control plane and supports long-running autonomous operation |

The next chapter examines the design principles behind these architectural decisions.
