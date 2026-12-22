# Chapter 4: The Runtime Engine

## Introduction

The runtime engine drives every round of an agent’s reasoning and action and manages the lifecycle of the session. It decides when the loop continues and when it stops, and it handles streaming responses, tool failures, and context overflow.

This chapter first implements the main loop, messages and state, and streaming. It then covers error recovery, drift correction, and token budgets, and ends with the MiniHarness runtime and the real-time control plane.

## How the Runtime Shapes System Behavior

- **Reliability**: Whether errors can be recovered from, and whether retries repeat side effects
- **Responsiveness**: How soon users see the first output, and which tools can run concurrently
- **Observability**: Whether events and logs are enough to reconstruct a failure
- **Cost**: When the context is compacted, and how usage is limited per task and billing period
- **Security**: Whether tool calls pass permission checks and argument validation before they run

The two reference systems organize the loop differently:

- **Claude Code** reports progress to the caller as an [asynchronous message stream](https://code.claude.com/docs/en/agent-sdk/agent-loop). Read-only tools can run concurrently, while tools that modify state run one at a time.
- **OpenClaw** organizes a run as a [pipeline serialized per session](https://docs.openclaw.ai/concepts/agent-loop), from intake to persistence. Different sessions can run in parallel.

## Chapter Outline

- 4.1: Implementing the Agent Loop
- 4.2: Message Type System and State Management
- 4.3: Streaming and Event-Driven Architecture
- 4.4: Error Handling and Failure Recovery
- 4.5: Detecting and Correcting Drift in Long-Running Tasks
- 4.6: Token Budgets and Dynamic Context Management
- 4.7: Hands-On: Implementing the MiniHarness Runtime
- 4.8: The Real-Time Control Plane
