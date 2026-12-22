## Chapter Summary

**The orchestration layer decides how to split tasks, in what order to run them, which agents do the work, and how to handle failures.**

- **Task decomposition (8.1)**: Represent dependencies as a DAG and use a topological sort to set the order. Tasks in the same layer can run in parallel. When a task fails, the failure policy stops the whole graph or skips only its dependents. Aim for an expected duration of 10 seconds to 10 minutes per task.
- **Model-generated task graphs (8.1.5)**: The model submits a plan through a tool call. Deterministic validation checks fields, references, cycles, and chain length. When validation fails, return the error list so the model can repair the plan, up to a fixed limit. When a task fails, freeze the completed nodes and replan only the remaining work.
- **State machines and workflows (8.2)**: A state machine describes branches, loops, and retries. Actions with side effects pause for approval or rejection. Checkpoints record executed actions so that recovery does not repeat them. If a crash comes before the record is written, the tool itself must be idempotent.
- **Deterministic code (8.2.7–8.2.8)**: Put fixed procedures in code and let the model decide when to call them. With programmatic tool calling, every subcall still passes through the harness's checks.
- **Multi-agent coordination (8.3)**: Subagents run in isolated contexts and return only selected results to the parent. Re-raise unhandled errors instead of treating them as empty results. Splitting work among three roles can improve quality but costs much more, so test it on your own tasks first.
- **Communication between agents (8.4)**: Message passing suits distributed systems and system-level isolation. Shared memory suits low-latency collaboration within one process and needs version numbers to prevent concurrent overwrites. At-least-once delivery can produce duplicates, so receivers must deduplicate by message ID.
- **MiniHarness implementation (8.5)**: `TaskManager` handles dependencies and retries, `WorkflowStateMachine` handles stages, and `AgentContext` isolates subagents. The runnable code is in `lab/mini_harness/orchestration/`.

| Task Characteristics | Consider First |
|---------|---------|
| Fixed steps that need approval or an audit trail | State machine workflow |
| Clear goal, but steps vary with the input | Model-generated task graph with validation |
| Large data volume, with intermediate results that need not enter the context | Programmatic tool calling |
| High quality requirements and unreliable self-evaluation | Separate planner, generator, and evaluator |

The next chapter explains how MCP provides tools for these tasks.
