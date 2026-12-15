# Chapter 8: Task Orchestration and Workflow Engines

An agent must coordinate tasks as well as make individual decisions. Complex business problems often require it to identify dependencies, run subtasks in order, and recover from errors or request human intervention.

This chapter covers task decomposition within a single agent, workflow engines based on finite-state machines, and coordination and communication among agents.

## Key Questions

1. **How can a single agent handle multiple tasks that cannot be performed atomically?** Claude Code provides 7 Task types (local_bash, local_agent, remote_agent, and others) that serve as the basis for task decomposition.
2. **How can we define complex workflow logic?** Claude Code's Coordinator mode follows four phases: Research → Synthesis → Implementation → Verification. OpenClaw's Lobster engine uses YAML workflow definitions and supports conditional branches, loops, and error handling. LangChain Deep Agents uses Interpreter Skills to encapsulate deterministic processes in importable code modules (see Section 8.2.7).
3. **How can multiple agents collaborate efficiently?** Claude Code provides a Task coordination mechanism, and OpenClaw supports multilevel agent hierarchies.
4. **How can agents communicate reliably?** Reliable communication requires a messaging protocol and mechanisms for managing shared state.

## How This Chapter Fits In

- **Previous chapter**: Chapter 7 introduced model integration and output governance.
- **Upcoming chapters**: Chapter 9 explores how the MCP ecosystem provides tools for tasks. Chapter 10 covers performance optimization for system-level orchestration.

## Preview of Key Concepts

- **Task decomposition graph (DAG)**: Break a complex problem into nodes in a directed acyclic graph.
- **State machine**: The core workflow abstraction, which defines state transitions and their conditions.
- **Multi-agent coordination**: Parallel and sequential execution, information exchange, and context isolation.
- **Communication protocol**: Message formats, delivery guarantees, and delivery order.

## Learning Path

1. 8.1 Understand the basic model of task decomposition.
2. 8.2 Learn how to define state machines and workflows.
3. 8.3 Explore different architectures for multi-agent coordination.
4. 8.4 Design an appropriate communication protocol.
5. 8.5 Implement a complete orchestration engine in MiniHarness.

## Chapter Outline

- 8.1 Complex Task Decomposition and Dependency Modeling
- 8.2 State Machines and Workflow Engines
- 8.3 Implementing Multi-Agent Orchestration in a Harness
- 8.4 Inter-Agent Communication
- 8.5 Hands-On: Adding an Orchestration Engine to MiniHarness
