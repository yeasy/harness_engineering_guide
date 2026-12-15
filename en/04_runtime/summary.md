## Chapter Summary

The harness runtime runs the agent loop, manages messages and state, streams output, and recovers from errors. It also detects drift, tracks token use, and responds to real-time control requests.

### Key Takeaways

#### The Runtime Engine and Two Design Approaches

The runtime coordinates reasoning, action, and observation on each pass through the loop. The two reference systems illustrate different approaches.

- **Claude Code’s asynchronous generator**: An event-driven loop built around the submitMessage() asynchronous generator supports real-time response streaming and concurrent tool execution. It works well for interactive tasks.
- **OpenClaw’s linear pipeline**: The pipeline runs each stage in sequence: intake → context assembly → inference → tool execution → persistence. It provides full traceability and works well for long-running autonomous tasks.

#### Design Trade-offs

The choice of pattern depends on the application’s requirements:

| Factor | Claude Code’s Asynchronous Model | OpenClaw’s Linear Model |
|--------|------------|------------|
| Traceability | Moderate (requires logging) | Excellent (explicit stages throughout) |
| Response latency | Low (streaming responses) | Higher (synchronous execution) |
| Concurrency | High (concurrent tool execution) | Low (one thread per session) |
| Debugging difficulty | Moderate (asynchronous code is harder to debug) | Low (deterministic execution order) |
| Long-running tasks | Fair (requires active management) | Excellent (comprehensive state management) |

#### Agent Loop Termination Conditions

Explicit termination conditions prevent infinite loops and unnecessary execution:

1. **No remaining tool calls**: The last message contains no tool calls.
2. **Turn limit**: Typically 10–30 turns.
3. **Token budget exhausted**: Inference cannot continue.
4. **Explicit stop signal**: The user cancels or the agent emits a stop marker.
5. **Goal achieved**: An autonomous agent checks whether it has reached its goal.

### Key Decisions in Message and State Management

#### Message Type System

A comprehensive message type system provides type safety and traceability:

| Field | Type | Description |
|------|------|------|
| role | `"user"` or `"assistant"` | Role of the message sender |
| content | array | Array of message content blocks, including:<br/>- TextBlock: Plain text<br/>- ToolUseBlock: Tool call request<br/>- ToolResultBlock: Tool execution result<br/>- ThinkingBlock: Reasoning process (optional) |

#### State Management Patterns

The two patterns involve different trade-offs:

- **Publish-subscribe**: Updates state in place and notifies subscribers through events. Overhead is low, but additional synchronization is required.
- **Immutable state**: Creates a new object for each change. The entire state history is traceable, but memory and processing costs are high.

### Why Streaming Matters

The runtime should parse tool inputs as the response streams in and schedule each tool for execution as soon as its input is complete. Waiting until the entire message arrives to process calls in a batch would forgo three key performance benefits:

1. Users can see the response as soon as the first byte arrives.
2. Tools can run concurrently.
3. The agent can begin the next round of reasoning as soon as tool results arrive.

**Event stream architecture**:

```mermaid
sequenceDiagram
    participant Agent as Agent
    participant Runtime as Runtime
    participant Tool as Tool Execution

    Agent->>Runtime: agent_start
    Runtime->>Runtime: turn_start
    Runtime->>Agent: text_delta (*)
    Runtime->>Runtime: tool_use_start
    Runtime->>Runtime: tool_input_delta (*)
    Runtime->>Runtime: tool_use_end
    Note over Tool: async execute
    Tool->>Runtime: tool_result
    Runtime->>Runtime: turn_end
    alt Continue
        Runtime->>Agent: continue
    else Finish
        Runtime->>Agent: finish
    end
```

### Layered Error Handling

| Error Type | Scope | Handling Strategy | Example |
|--------|--------|---------|------|
| Tool execution error | One tool | Retry or return the error as an observation | File not found |
| API call error | Current turn | Retry with exponential backoff | Rate limit, timeout |
| Output parsing error | Current result | Validate arguments, regenerate output | Malformed JSON |
| Context overflow | Entire session | Automatic compaction, history management | Token limit exceeded |

**OpenClaw’s “errors as observations” approach**: The runtime converts every error into a ToolResultBlock and sends it back to the agent so it can learn and adjust.

### Detecting and Correcting Drift in Long-Running Tasks

#### Signs of Drift

- Goal forgetting: The agent forgets the original task.
- Goal substitution: An intermediate goal replaces the primary goal.
- Scope creep: The scope of the task gradually expands.
- Directional drift: Reasoning strays from the optimal path.

#### Detection Methods

1. **Heuristics**: Match keywords and detect repeated actions.
2. **Semantic analysis**: Use vector similarity to measure semantic distance from the original goal.
3. **Constraint checks**: Check limits on token count, tool calls, and execution time.

#### Correction Strategies

1. **Mandatory reflection**: Periodically insert a reflection step that requires the agent to reassess its progress (OpenClaw).
2. **Checkpoint recovery**: Save intermediate states and roll back when drift occurs.
3. **Constraint validation**: Enforce hard limits to keep the agent within bounds.

### Token Budget Management in Practice

#### Budget Breakdown

The following example shows how to allocate a token budget:

| Budget Item | Allocation | Description |
|---------|------|------|
| **Total budget** | **200,000 tokens (example)** | Check the current model catalog for the model’s actual context window |
| System prompt | ~500 | System-level instructions |
| Message history | ~50,000 | Messages in context |
| Tool schemas | ~5,000 | Tool definitions |
| User input | ~2,000 | Current query |
| Remaining reserve | ~142,500 | **Total** |
| &ensp;&ensp;Reserved for reasoning | 100,000 | Reasoning process |
| &ensp;&ensp;Available for output | ~42,500 | Usable output space |

#### Management Strategies

1. **Estimate before sending**: Estimate the token count before sending a request to avoid exceeding the limit.
2. **Automatic compaction**: Triggering compaction at 80% and memory consolidation at 70% are example defaults in this book’s MiniHarness. Production systems do not use fixed percentages. OpenClaw’s [official reference](https://docs.openclaw.ai/reference/session-management-compaction) sets the threshold at the model’s context window minus a built-in reserve. Claude Code uses an absolute token threshold. Its [official documentation](https://code.claude.com/docs/en/model-config#sonnet-5-context-window) gives a default of about 967K tokens for Sonnet 5 with a 1M context window. You can adjust it with `CLAUDE_CODE_AUTO_COMPACT_WINDOW`.
3. **Segment history**: Keep the most important messages and discard those in the middle.
4. **Dynamic boundaries**: Cache the system prompt separately from dynamic context (Claude Code).

### Lessons from Implementing MiniHarness

Building a complete runtime from scratch illustrates several principles:

1. **Architectural layering matters**: Clearly separate the model, event, tool, and runtime layers.
2. **Asynchronous programming is essential**: Use asyncio to implement an efficient event-driven loop.
3. **Testability**: Each component can be tested and extended independently.
4. **Extensibility**: Registries, tool abstractions, and an event system make the runtime easy to extend.

### Connections to Other Parts of the System

The runtime engine is the hub of the harness. The following diagram shows how it interacts with other subsystems:

```mermaid
graph TB
    subgraph "Runtime Engine (Agent Loop)"
        ToolLayer["<b>Tool Layer</b><br/>Execute tools<br/>Manage tools"]
        MemorySystem["<b>Memory System</b><br/>Context<br/>assembly"]
        ModelIntegration["<b>Model Integration</b><br/>Inference calls<br/>Output controls"]

        ToolLayer -->|Message flow| CoreEngine["<b>Core: Message Flow</b><br/>State management<br/>Event-driven execution"]
        MemorySystem -->|Message flow| CoreEngine
        ModelIntegration -->|Message flow| CoreEngine
    end

    style ToolLayer fill:#e8f4f8,stroke:#4a90a4,stroke-width:2px,color:#000000
    style MemorySystem fill:#e8f4f8,stroke:#4a90a4,stroke-width:2px,color:#000000
    style ModelIntegration fill:#e8f4f8,stroke:#4a90a4,stroke-width:2px,color:#000000
    style CoreEngine fill:#f5e8f4,stroke:#a44a90,stroke-width:2px,color:#000000
```

### Suggested Learning Path

1. **Getting started**: Understand the basic agent loop (Think-Act-Observe).
2. **Next steps**: Compare the trade-offs between the two implementation patterns and choose a suitable architecture.
3. **Hands-on practice**: Implement MiniHarness or extend it by adding a real model, a memory system, or other features.
4. **Further study**: Explore optimizations for specific scenarios, including streaming, drift detection, and token management.
5. **Production**: Apply these principles and patterns in real projects.

### Key Terms at a Glance

| Term | Definition |
|------|------|
| Agent loop | Repeated cycle of thinking, acting, and observing |
| Message window | Amount of message history retained in context |
| Token budget | Maximum number of tokens allowed for a single inference call |
| Drift detection | Identifying when an agent strays from its goal |
| Streaming | Real-time interaction between response generation and tool execution |
| Event-driven programming | Asynchronous programming model based on events |
| Tool execution | Running an external tool or function that the agent calls |
| Context assembly | Combining system instructions, history, and tool information into input for inference |
| Immutable state | A new state object is created for each change |
| Publish-subscribe | Subscribers receive event notifications when state changes |

### Suggested Further Reading

- Chapter 5 (Tool Layer): Tool registration, discovery, and permission management
- Chapter 6 (Memory System): How long-term memory supports the agent loop
- Chapter 7 (Model Integration): Inference calls, output controls, and quality control
- Chapter 10 (Production Deployment): Runtime observability, monitoring, and scaling

### Exercises

1. **Extend MiniHarness**: Add tools for reading and writing files and making network requests.
2. **Implement drift detection**: Add a simple drift detection mechanism to MiniHarness.
3. **Manage tokens**: Implement automatic message compaction based on message count or character count.
4. **Compare implementations**: Implement both a linear pipeline and an asynchronous generator, then compare their performance.
5. **Integrate a live API**: Connect MiniHarness to a real LLM API, such as Claude’s.

### Real-Time Control Plane

In long-running agent systems, the control plane allows intervention at runtime:

- **Checkpoint management**: Serialize the agent’s complete state at safe points so execution can resume after a pause.
- **Pause and resume**: Pause gracefully to preserve state consistency.
- **Action stream**: Stream every agent action in real time over SSE/WebSocket.
- **Intervention points**: Allow external systems to inject control logic at designated points.
- **Cost and safety controls**: Token budgets, API call limits, timeouts, and a kill switch.

### Next Chapter

MiniHarness provides a working implementation of these ideas.

Chapter 5 examines how the **tool layer** defines, registers, executes, and dynamically loads tools and manages permissions.
