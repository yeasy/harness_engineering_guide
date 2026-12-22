# Chapter 5: Tool Layer Design

## Introduction

Agents use tools to query and change external systems. The agent loop decides when to act. The tool layer decides which actions are available and how to stop calls that are unauthorized, invalid, or too slow.

## Three Core Questions About the Tool Layer

1. **Tool abstraction**. How can one interface support Bash, file systems, network requests, databases, and APIs?

2. **Tool execution**. How should the harness enforce permissions, handle timeouts and errors, and return results safely?

3. **Tool discovery**. How does the agent learn which tools are available and how to use them? When should it rely on a fixed list, and when should it discover tools at runtime?

## How the Two Reference Systems Approach Tools

### Claude Code’s Design

- **Built-in tools and extensions**: [Built-in tools](https://code.claude.com/docs/en/tools-reference) cover files, commands, the web, subagents, and task management. MCP servers add more.
- **Tool<Input,Output,Progress> generic interface**: Provides type safety and supports progress reporting.
- **buildTool() factory function**: Constructs every tool the same way.
- **Deferred loading with shouldDefer**: Keeps a tool's definition out of the context until the model needs it.
- **FileStateCache**: Caches file state.
- **Concurrent execution**: [Read-only tools can run concurrently, while tools that modify state run sequentially](https://code.claude.com/docs/en/agent-sdk/agent-loop#parallel-tool-execution).

### OpenClaw’s Design

- **Two-layer architecture of Tools + Skills**:
  - **Tools**: Low-level capabilities (Bash, files, search)
  - **Skills**: Markdown instructions that tell the agent when and how to use tools
- **Seven priority levels for loading skills**: Workspace skills rank highest, and extra directories and plugin skills rank lowest. See Section 5.4.3.
- **Tool policies**: Layers of allow and deny rules filter the available tools.
- **Concurrent execution**: Tools can run concurrently by default. Those that declare [`executionMode: "sequential"`](https://docs.openclaw.ai/plugins/tool-plugins) run one at a time.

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
2. The six stages of the tool execution pipeline: discovery → permission check → input validation → execution → result processing → recording
3. The implementation characteristics and trade-offs of different tool types
4. Why dynamic tool discovery is necessary and how to implement it
5. How to implement an extensible tool system in Python

## How Tools and Skills Relate

A skill tells the agent how to carry out a type of task. Tools still perform the actual operations.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"fontSize": "14px", "primaryColor": "#FFFFFF", "primaryBorderColor": "#A8A8A8", "primaryTextColor": "#161616", "lineColor": "#8D8D8D", "edgeLabelBackground": "#FFFFFF", "clusterBkg": "#F7F8FA", "clusterBorder": "#DDE1E6", "titleColor": "#525252"}, "flowchart": {"curve": "basis", "nodeSpacing": 36, "rankSpacing": 46, "padding": 14, "wrappingWidth": 240}}}%%
flowchart TB
    accTitle: How skills and tools relate
    accDescr: The agent receives user instructions, reads the skill that explains how to combine tools, and then calls the tools. Tools operate on underlying systems such as bash, the file system, and the network through a uniform interface and return results to the agent.
    U("`**User instructions**`")
    S("`**Skills**
    SKILL.md, how to combine tools`")
    A("`**Agent**
    decides the next action`")
    T("`**Tools**
    uniform interface, one responsibility`")
    B("`**Underlying systems**
    bash, file system, network`")
    U -->|"Assign a task"| A
    S -->|"Give the method"| A
    A -->|"Call"| T
    T -->|"Return results"| A
    T -->|"Operate on"| B
```

## Design Decisions at a Glance

| Decision | Claude Code | OpenClaw | MiniHarness |
|--------|-------------|---------|------------|
| Tool interface | Tool<I,O,P> | Tool objects with parameter schemas | Asynchronous abstract base class |
| Execution model | Concurrent reads, sequential writes | Concurrent by default, sequential if declared | Sequential (extensible) |
| Permission management | Permission rules plus each tool's own check | Tool policies | check_permissions() hook |
| Discovery mechanism | Built-in and MCP tools, with deferred loading | Built-in and plugin tools, plus skills loaded by seven priority levels | Registry |
