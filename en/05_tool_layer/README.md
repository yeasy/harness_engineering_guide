# Chapter 5: Tool Layer Design

## Introduction

Agents use tools to query or change external systems and to make decisions about them. The tool layer determines what an agent can do and how secure, maintainable, and extensible the system is.

The agent loop governs how the agent reasons and acts. The tool layer determines which actions are available.

## Three Core Questions About the Tool Layer

1. **Tool abstraction**. How can one interface support Bash, file systems, network requests, databases, and APIs?

2. **Tool execution**. How should the harness enforce permissions, handle timeouts and errors, and return results safely?

3. **Tool discovery**. How does the agent learn which tools are available and how to use them? When should it rely on a fixed list, and when should it discover tools at runtime?

## How the Two Reference Systems Approach Tools

### Claude Code’s Design

- **Built-in tools and extensions**: Both are tightly integrated, and each tool is optimized for a specific use case.
- **Range of tool types**: 8 execution tools, 3 network tools, 8 agent tools, and 5+ specialized built-in tools.
- **Tool<Input,Output,Progress> generic interface**: Provides type safety and supports progress reporting.
- **buildTool() factory function**: Constructs tools dynamically.
- **Deferred loading with shouldDefer**: Conditions determine whether to load a tool.
- **FileStateCache context cache**: Selectively caches tool execution results.
- **Asynchronous execution**: StreamingToolExecutor invokes multiple tools concurrently.

### OpenClaw’s Design

- **Two-layer architecture of Tools + Skills**:
  - **Tools**: Low-level capabilities (Bash, files, search)
  - **Skills**: High-level operations expressed as Markdown instructions
- **Seven priority levels for loading skills**, from highest to lowest:
  1. Workspace skills
  2. Project agent skills
  3. Personal agent skills
  4. Managed skills
  5. Workshop skills
  6. Bundled skills
  7. Extra directories and plugin skills
- **Tool policies**: A tiered permission model with allow and deny rules.
- **Single-threaded sequential execution**: Tools run one at a time, and results can be serialized.

## Chapter Outline

- 5.1: Designing an Abstract Tool Interface
- 5.2: The Tool Execution Pipeline
- 5.3: The Tool Type System
- 5.4: Dynamic Discovery and Loading
- 5.5: Hands-On: Implementing the MiniHarness Tool Layer
- Chapter Summary

## Learning Objectives

By the end of this chapter, you should understand:

1. How to define a common tool interface that supports asynchronous execution, progress reporting, and permission checks
2. How the complete tool execution pipeline works: discovery → validation → execution → caching
3. The implementation characteristics and trade-offs of different tool types
4. Why dynamic tool discovery is necessary and how to implement it
5. How to implement an extensible tool system in Python

## How Tools and Skills Relate

Tools and skills form a hierarchy.

```mermaid
graph TD
    A["User instructions"] --> B["<b>Skills (high-level instructions)</b><br/>Defined in Markdown<br/>.skill files<br/>Agents can combine and execute skills"]
    B --> C["<b>Tools (low-level capabilities)</b><br/>Abstract interface<br/>Single responsibility<br/>Managed by the system"]
    C --> D["<b>Underlying systems</b><br/>bash/fs/network<br/>Implement the capabilities"]

    style A fill:#f5e8f4,stroke:#a44a90,stroke-width:2px,color:#000000
    style B fill:#e8f4f8,stroke:#4a90a4,stroke-width:2px,color:#000000
    style C fill:#e8f4f8,stroke:#4a90a4,stroke-width:2px,color:#000000
    style D fill:#f5e8f4,stroke:#a44a90,stroke-width:2px,color:#000000
```

## Design Decisions at a Glance

| Decision | Claude Code | OpenClaw | MiniHarness |
|--------|-------------|---------|------------|
| Tool interface | Tool<I,O,P> | Tool Protocol | Async Protocol |
| Execution model | Concurrent | Sequential | Sequential (extensible) |
| Error handling | Catches exceptions | Treats errors as observations | Combines both approaches |
| Permission management | check_permissions() | Tool policies | Basic implementation |
| Caching | FileStateCache | Session memory | Simple cache |
| Discovery mechanism | Predefined tools | Seven priority levels | Registry |
