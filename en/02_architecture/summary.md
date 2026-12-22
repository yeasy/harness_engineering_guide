## Chapter Summary

The three-layer reference architecture defines responsibilities and interfaces for the core components. The example implementations illustrate how to adapt the design while preserving controls across layers.

### Core Architecture Model

**Three-Layer Reference Architecture with Cross-Cutting Concerns**

The harness separates responsibilities across three layers and a set of cross-cutting concerns.

```mermaid
graph TB
    A["<b>Access Layer</b><br/>(User and system interfaces, protocol adaptation)"]
    B["<b>Orchestration Layer (Optional)</b><br/>(Multi-agent orchestration and task decomposition)"]
    C["<b>Agent Core Layer</b><br/>(Primary workspace for single-agent execution)"]
    D["<b>Runtime Engine</b><br/>(Loop controller)"]
    E["Model Integration and Output Governance"]
    F["Tool Layer"]
    G["Memory Subsystem"]
    H["Cross-Cutting Concerns: Security / Observability / Storage"]

    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
    C --> G

    D -.-> H
    E -.-> H
    F -.-> H
    G -.-> H

    style C fill:#e8f4f8
    style D fill:#fff4e6
    style E fill:#fff4e6
    style F fill:#fff4e6
    style G fill:#fff4e6
    style H fill:#f0f0f0
```

Figure 2-5. Overview of the three-layer harness architecture and its cross-cutting concerns

This architecture is consistent with the hub-and-spoke subsystem model in Chapter 1. Model calls, tool execution, and memory updates alternate within the same runtime engine loop. They therefore belong in a single layer, the agent core layer. Splitting them across separate layers would introduce an artificial distinction.

### Agent Core Layer Design in Depth

The agent core layer is the heart of the harness. It contains four closely coordinated subsystems (the runtime engine, model integration and output governance, the tool layer, and the memory subsystem).

#### Runtime Engine

The runtime engine implements the agent's execution loop.

1. **Perceive** — Retrieve relevant information from memory.
2. **Reason** — Call the LLM to reason about the task.
3. **Decide** — Extract the intended tool calls.
4. **Act** — Perform operations through the tool layer.
5. **Learn** — Update memory and state.
6. **Evaluate** — Decide whether to run another iteration.

Key design patterns include state machine management, asynchronous coordination, and timeout control.

#### Tool Layer

The tool layer provides secure, standardized access to external systems.

- **Tool registry** — Manages all available tools.
- **Parameter validation** — Checks formats and types.
- **Permission checks** — Verify authorization to execute a tool.
- **Isolated execution** — Runs tools in a sandbox to prevent side effects.
- **Result normalization** — Provides a consistent output format.

#### Memory Subsystem

The memory subsystem organizes memory into tiers by lifetime.

- **Working memory** — The context window for the current conversation (the LLM context)
- **Short-term memory** — Session summaries and temporary state held in memory or files
- **Long-term memory** — Knowledge persisted across sessions in a database, with a vector index for semantic retrieval

Together, these three tiers allow agents to learn and improve over time.

### Security and Observability

Two cross-cutting concerns span the entire system.

#### Key Elements of the Security Layer

1. **Permission management** — A six-level permission model (from Manual Only to Full Trust) whose checks distinguish allow, needs approval, and deny
2. **Sandbox isolation** — Isolation at the process, container, or VM level
3. **Audit logging** — Records of all critical operations
4. **Input validation** — Protection against injection attacks

#### Three Pillars of Observability

1. **Logs** — Structured, searchable event records
2. **Traces** — Distributed traces that capture the full path of a request
3. **Metrics** — Performance measurements and trend analysis

### Interface Specifications Between Layers

Clear interfaces form the foundation of a modular system.

#### Common Message Format

All communication between layers uses structured Message objects.

- **Message base class**
  - ToolCallMessage (tool call)
  - ToolResultMessage (tool result)
  - Message(type=MessageType.TEXT) (text message)

#### Tool Call Protocol

Tool calls follow a standard request-response pattern.

```mermaid
flowchart TD
    A["ToolCallRequest"] -->|Execute| B["ToolCallResponse"]

    style A fill:#e3f2fd
    style B fill:#e8f5e9
```

Figure 2-6. Request-response pattern for tool calls

#### Event Stream Specification

The event bus implements the publish-subscribe pattern to support asynchronous communication and decouple subsystems.

### Comparison of Reference Implementations

#### OpenAI Codex

- **Language** — Rust as the primary language (see the official repository statistics for the exact share), with a modular structure spanning 60+ Cargo crates
- **Security** — Two layers of defense combining the execpolicy policy engine and platform-native sandboxing
- **Context** — Prompt caching and asynchronous compaction, with linear cost growth
- **Orchestration** — Hierarchical delegation to subagents, supporting 3+ levels of depth

Strengths include system-level performance and security guarantees, making Codex suitable for workloads with strict latency and isolation requirements.

#### Claude Code

- **Language** — TypeScript (~500,000 lines), with type safety
- **Architecture** — Modular design with 40+ feature gates
- **Orchestration** — Dynamic multi-agent coordination through Coordinator
- **Integration** — 24+ built-in tools plus MCP extensions

Strengths include fast response times, type safety, and ease of integration.

#### OpenClaw

- **Communication** — Persistent WebSocket connections with heartbeats
- **Architecture** — Gateway WebSocket as the single control plane, plus node transport
- **Workflow** — The deterministic Lobster engine
- **Memory** — MEMORY.md and daily memory files (SOUL.md defines behavioral constraints)

OpenClaw supports long-term autonomous operation, making it suitable for persistent applications.

### MiniHarness Scaffold

This chapter initialized the MiniHarness project.

#### File Structure

The full MiniHarness project structure is shown below.

- **lab/**
  - pyproject.toml - Project configuration and dependencies
  - **mini_harness/**
    - **core/** - Core interface definitions
      - message.py
      - tool.py
      - agent.py
      - event.py
    - **tools/** - Tool registry
      - registry.py
    - **utils/** - Utility functions
      - config.py
  - **tests/unit/** - Test suite
    - test_core.py
    - test_tools.py

#### Core Interfaces Defined

- **Message** — Common message type
- **Tool/ToolDefinition** — Tool abstraction
- **Agent** — Agent configuration
- **Event** — Event definition
- **ToolRegistry** — Tool management

#### Runnable Code

The implementation includes complete type definitions, serialization, registry logic, and basic unit tests.

### How This Chapter Relates to the Others

The following diagram shows how the chapters build on one another.

```mermaid
flowchart TD
    A["Chapter 1 (Introduction)"] -->|Define basic concepts| B["Chapter 2 (Architecture Overview) ← You are here"]
    B -->|Define design principles| C["Chapter 3 (Design Principles)"]
    C -->|Implement permissions and validation| D["Chapters 4–8 (Subsystems in Depth)"]
    D -->|Implement the details of each layer| E["Chapters 9–14 (Advanced Topics)"]
    E -->|Production deployment, reliability, security hardening| F["Complete"]

    style A fill:#e8f5e9
    style B fill:#fff9c4,stroke:#ffb74d,stroke-width:2px
    style C fill:#e8f5e9
    style D fill:#e3f2fd
    style E fill:#f3e5f5
```

Figure 2-7. Chapter structure and learning path for Harness Engineering Guide

### Key Takeaways

| Concept | Description | Implementation |
|------|------|---------|
| Layered architecture | Three layers and cross-cutting concerns with clear responsibilities | Access layer, orchestration layer, and agent core layer, plus security, observability, and storage |
| Execution loop | The agent's core loop cycles through perception, reasoning, decision, and action | Step implementation in RuntimeEngine |
| Tool abstraction | A common interface to different external systems | ToolRegistry and the Tool base class |
| Three-tier memory | Working, short-term, and long-term memory support learning, with a vector index for semantic retrieval | MemoryManager design |
| Permission management | Six trust levels, from Manual Only to Full Trust | PermissionManager and AuditLog |
| Observability | Logs, traces, and metrics | Logger, Tracer, MetricsCollector |
| Interface specifications | Clear message formats and protocols | Message, ToolCallRequest/Response |

### Common Design Questions and Answers

#### Q: Why have an orchestration layer?

**A**: When a task is too complex for a single agent, the orchestration layer breaks it down, assigns subtasks to specialized agents, and combines the results. In simple systems, the orchestration layer can be very thin.

#### Q: Why do we need three tiers of memory?

**A**: Different use cases have different memory requirements. Working memory provides fast access to the current context. Short-term memory retains session summaries and state. Long-term memory preserves knowledge across sessions and uses a vector index for semantic retrieval. Together, the three tiers form a complete memory system, with each tier retaining information longer than the last.

#### Q: Do permission checks in the tool layer duplicate those in the security layer?

**A**: The two layers should not maintain independent policies. The security layer provides a shared service for policy decisions. The tool layer checks local preconditions and the capabilities required by the supplied arguments. Output governance applies the same policy decision before execution. This preserves both fine-grained control and system-wide consistency.

#### Q: Why do we need an event bus?

**A**: The event bus decouples subsystems. The monitoring system can subscribe to all events for observability, and the permission system can subscribe to tool execution events. The runtime engine needs no direct dependency on either system.

### What to Study Next

1. **Chapter 3** — Explore the design principles in depth, especially constraint-first design and progressive trust.
2. **Chapter 4** — Implement the complete runtime engine, including error handling and retry policies.
3. **Chapter 5** — Implement adapters for various tools and learn how to integrate real systems.
4. **Chapter 6** — Implement the memory system, including vector database integration.

### Code Review Checklist

After building the scaffold in this chapter, check the following items.

- [ ] The project directory structure is complete.
- [ ] Dependencies are configured correctly in pyproject.toml.
- [ ] The core interfaces (message, tool, agent, event) are defined.
- [ ] The tool registry is implemented correctly.
- [ ] All unit tests pass.
- [ ] Code style is consistent (formatted with Black).
- [ ] Type hints are complete (checked with mypy).
- [ ] Documentation comments are adequate.

Once these checks pass, MiniHarness is ready for further feature development.
