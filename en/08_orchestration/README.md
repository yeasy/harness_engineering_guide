# Chapter 8: Task Orchestration and Workflow Engines

A complex job often has to be split into interdependent subtasks that run in order, recover from errors automatically, or go to a human when recovery fails. This chapter covers the design of task orchestration and workflow engines. It discusses task decomposition, state machines and workflows, multi-agent coordination, and communication between agents, and then builds an orchestration engine in MiniHarness.

## Key Questions

1. **How do you split a job that cannot be done in one step?** Record the dependencies in a DAG. A developer writes the task graph or a model generates it, and the harness validates it and schedules tasks by dependency.
2. **How can we define complex workflow logic?** A state machine can describe branches, loops, and approvals. Products also offer their own approaches. OpenClaw’s Lobster runs the steps declared in a YAML or JSON file. Claude Code’s dynamic workflows schedule subagents from a script. Interpreter Skills in LangChain Deep Agents package fixed procedures as code modules.
3. **How can multiple agents collaborate?** Isolate their contexts, define how errors propagate, and divide the work by role.
4. **How can agents communicate reliably?** Acknowledge and deduplicate messages, and protect shared data from concurrent overwrites.

## How This Chapter Fits In

- **Previous chapter**: Chapter 7 introduced model integration and output governance.
- **Upcoming chapters**: Chapter 9 explores how the MCP ecosystem provides tools for tasks. Chapter 10 covers configuration and performance in production.

## Preview of Key Concepts

- **Task decomposition graph (DAG)**: Break a complex problem into nodes in a directed acyclic graph.
- **State machine**: Describes a workflow with states, transitions, and conditions.
- **Multi-agent coordination**: Parallel and sequential execution, information exchange, and context isolation.
- **Communication protocol**: Message formats, delivery guarantees, and delivery order.

## Chapter Outline

- 8.1 Complex Task Decomposition and Dependency Modeling
- 8.2 State Machines and Workflow Engines
- 8.3 Implementing Multi-Agent Orchestration in a Harness
- 8.4 Inter-Agent Communication
- 8.5 Hands-On: Adding an Orchestration Engine to MiniHarness
