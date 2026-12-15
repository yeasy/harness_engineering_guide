## Chapter Summary

### Review of Core Concepts

#### 8.1 Task Decomposition and Dependency Modeling

**Key concepts**:

- DAG model: A directed acyclic graph represents task dependencies.
- Claude Code’s 7 task types: local_bash, local_agent, remote_agent, in_process_teammate, workflow, monitor_mcp, dream
- Task ID format: parent#type#sequence, with support for nesting
- Task lifecycle: pending → running → completed/failed/killed

**Practical guidelines**:

- Choose an appropriate task granularity (10 seconds to 10 minutes).
- Distinguish data dependencies from control-flow dependencies.
- Define retry and timeout policies for each task.
- Use topological sorting to determine execution order.
- When a model generates the task graph, use a tool call to obtain a structured plan. Run it only after deterministic checks validate the fields, references, absence of cycles, and chain lengths. If validation fails, return the list of errors to the model for correction. Limit the number of attempts.
- After a task fails, freeze completed nodes and replan only the remaining work.

#### 8.2 State Machines and Workflow Engines

**Core concepts**:

- Finite state machine (FSM): States, events, transitions, an initial state, and accepting states
- OpenClaw Lobster engine: Declarative workflow definitions in YAML
- Deterministic execution: Identical inputs guarantee identical outputs.
- Pausing before side effects: Wait for human approval before making changes.
- Programmatic tool calling: The model writes code on the fly to chain tools together. Each individual call still goes through the harness for execution and validation.

**Workflow elements**:

- State types: initial, normal, final, error, wait, parallel
- Conditional transitions: Branches based on the runtime context
- Error handling: on_state, retry, fallback_state
- Checkpointing and recovery: Resume execution where it stopped.

**Practical guidelines**:

- Define workflows in YAML to simplify version control and auditing.
- Use a template language such as Jinja2 for conditional expressions.
- Give states clear names and define transition conditions precisely.
- Plan for error handling and recovery from timeouts.

#### 8.3 Multi-Agent Orchestration Architectures

**Four coordination patterns**:

1. **Network**: Agents communicate as equals over peer-to-peer connections.

   - Best suited for academic discussions and decentralized decision-making
   - Drawbacks: Complex communication and difficulty maintaining consistency

2. **Supervisor**: One supervisor manages multiple workers.

   - Best suited for clearly divided responsibilities and quality control
   - Drawback: The supervisor becomes a bottleneck.

3. **Hierarchical**: Higher levels plan the work, and lower levels execute it.

   - Best suited for large-scale tasks and complex task decomposition
   - Drawbacks: Communication latency and implementation complexity

4. **Parallel**: A pipeline processes data.

   - Best suited for streaming data processing and multistep validation
   - Drawbacks: Strict ordering and difficulty backtracking

**Claude Code Coordinator pattern**:

- Research: Develop a thorough understanding of the problem.
- Synthesis: Integrate the information and develop a plan.
- Implementation: Execute the plan.
- Verification: Verify the quality of the results.

**Context isolation**:

- Use ContextVar to implement context variables.
- Allow agents to inherit the parent context while keeping local state isolated.
- Give each agent its own execution log and variable namespace.

**Practical guidelines**:

- Choose a coordination pattern that fits the problem.
- The Coordinator pattern works particularly well for knowledge work.
- Isolate contexts to prevent data contamination.
- Account for the overhead and latency of communication between agents.

#### 8.4 Interagent Communication

**Comparison of two approaches**:

| Feature | Message Passing | Shared Memory |
|------|--------|--------|
| Coupling | Loose | Tight |
| Latency | High | Low |
| Distributed use | Well suited | Difficult |
| Synchronization complexity | Low | High |

**Claude Code’s hybrid approach**:

- Task-Notification XML: Explicit message flow
- Scratchpad: Shared memory region
- Streamable HTTP: Interprocess communication

**Communication protocol design principles**:

1. **Reliability**:

   - At-least-once delivery
   - Idempotency (duplicate messages cause no additional side effects)
   - Acknowledgments (the sender must receive confirmation of delivery)

2. **Ordering guarantees**:

   - Process critical messages in first-in, first-out (FIFO) order.
   - Assign sequence numbers to messages.
   - Build queues that preserve message order.

3. **Backpressure control**:

   - Monitor queue length.
   - Send feedback to the sender to prevent overflow.
   - Adjust throughput dynamically.

**OpenClaw multichannel routing**:

- Support for 20+ platforms (HTTP, email, Slack, databases, and others)
- A common internal message format
- Message conversion for each channel
- Priority and retry policies

**Practical guidelines**:

- Use message passing as the safer default.
- Define a common message format to simplify conversion.
- Implement reliable delivery with retries and acknowledgments.
- Account for backpressure and flow control.

#### 8.5 Implementing the MiniHarness Orchestration Engine

**Core components**:

1. **TaskManager**:

   - Manages task definitions and execution records
   - Checks whether dependencies are satisfied
   - Emits task completion notifications

2. **WorkflowStateMachine**:

   - Maintains the current state
   - Evaluates transition conditions
   - Keeps an execution log

3. **AgentContext**:

   - Isolates each agent’s execution context
   - Stores variables locally and supports lookups in the parent context
   - Keeps an execution log

4. **SubAgentFactory**:

   - Creates subagents dynamically
   - Creates an isolated context for each subagent
   - Supports asynchronous execution

5. **OrchestrationEngine**:

   - Coordinates TaskManager and StateMachine
   - Runs tasks and performs state transitions in a loop
   - Handles asynchronous task notifications

**Main features**:

- Full task lifecycle management
- DAG dependency resolution and topological sorting
- FSM-based workflow execution
- Dynamic creation and isolation of subagents
- Asynchronous notification handling

**Practical guidelines**:

- Define task dependencies clearly.
- Build workflows with StateDefinition and TransitionDefinition.
- Use AgentContext to isolate execution contexts.
- Handle asynchronous notifications and state transitions.

### How This Chapter Fits into the Harness

#### Connections to Other Chapters

- **Previous chapter** (Chapter 7): Model integration and output governance
- **This chapter**: Coordination of multiple tasks and workflow orchestration
- **Next chapter** (Chapter 9): Providing tasks with access to MCP tools
- **Later chapter** (Chapter 10): Optimizing orchestration performance and configuration
- **Final chapter** (Chapter 11): Ensuring reliable orchestration

#### Summary of Design Principles

1. **Determinism**: Identical inputs produce identical execution paths.
2. **Auditability**: Keep a complete execution history and decision log.
3. **Recoverability**: Support recovery from checkpoints.
4. **Extensibility**: Allow new task types and states.
5. **Loose coupling**: Use message passing to keep components loosely coupled.

### Frequently Asked Questions and Best Practices

#### Q1: How should I choose task granularity?

**Answer**: Use the expected execution time of a single task as a guide:

- <10 seconds: Tasks are usually too fine-grained. Consider combining several operations.
- 10 seconds to 10 minutes: The ideal range.
- >10 minutes: Consider breaking the task down further.

#### Q2: Which multi-agent pattern should I use?

**Answer**:

- The problem has a clear division of labor → Supervisor pattern
- There are >5 agents organized in a hierarchy → Hierarchical pattern
- The problem requires complex knowledge synthesis → Coordinator pattern
- Input and output form a linear stream → Parallel pattern

#### Q3: How should I handle task failures?

**Answer**:

1. Define max_retries and a retry policy (exponential backoff).
2. Distinguish transient errors from permanent errors.
3. Log errors in detail to simplify debugging.
4. Provide a way for humans to intervene.

#### Q4: How can I ensure workflow idempotency?

**Answer**:

1. Make each task’s execution logic idempotent.
2. Use checkpoints to avoid repeating work.
3. Use transactions or compensating actions.
4. Record completed operations.

#### Q5: How should I monitor long-running workflows?

**Answer**:

1. Log key steps.
2. Check task status periodically.
3. Set up timeout alerts.
4. Provide a way to pause and resume execution.

### Code Snippet Quick Reference

#### Building a DAG

```python
dag = TaskDAG()
dag.add_task(task_def)
order = dag.topological_sort()
groups = dag.get_parallelizable_groups()
```

#### Defining a Workflow

```python
states = [StateDefinition(...), ...]
transitions = [TransitionDefinition(...), ...]
executor.initialize("start_state", context)
```

#### Creating a Subagent

```python
factory = SubAgentFactory("parent")
subagent = factory.create_subagent("sub1", TaskType.LOCAL_AGENT)
result = await subagent.execute(task, parent_context)
```

#### Sending a Notification

```python
notification = TaskNotification(
    task_id="task_0",
    state=TaskState.COMPLETED,
    result={...},
    next_tasks=["task_1", "task_2"]
)
```

### Future Extensions

#### Short-Term Improvements

1. Add support for task priorities.
2. Automatically retry tasks that time out.
3. Improve error handling and recovery.
4. Add workflow visualization.

#### Long-Term Plans

1. Support dynamic task generation (adding tasks at runtime).
2. Distribute orchestration across multiple machines.
3. Provide high availability through recovery from orchestrator failures.
4. Support adaptive execution by adjusting parallelism dynamically based on available resources.

### Chapter Recap

The MiniHarness orchestration engine combines task decomposition, finite-state workflows, and communication among agents.

- **The DAG model** provides a mathematical foundation for task decomposition and dependency management.
- **FSM-based workflows** support conditional branching, loops, and error handling.
- Choose a **multi-agent coordination** pattern that fits the task.
- Agents depend on **reliable communication** to coordinate their work.
- **The hands-on implementation** shows how these concepts fit together in a complete system.

These concepts lay the groundwork for the chapters that follow on MCP tool integration, production optimization, and reliability.
