## Chapter Summary

The runtime engine repeats inference and tool calls, and it ensures that the loop can stop, errors can be recovered from, usage stays within budget, and outsiders can intervene.

- **Agent loop (4.1)**: The loop is complete only when the model finishes normally without requesting a tool. A truncated or refused response is not a final answer. Turn limits, budgets, and cancellation signals keep the loop from running forever.
- **Messages and state (4.2)**: Each tool result points to one tool call through `tool_use_id`, and trimming keeps or drops the two together. Mutable state is cheap to update, while immutable state is easy to inspect and read concurrently.
- **Streaming (4.3)**: Text deltas are forwarded immediately, but a tool can be scheduled only when its arguments are complete. Read-only tools can run early, and writes wait until the response ends normally. After a cancellation, add results for unfinished calls.
- **Error recovery (4.4)**: Tool errors go back to the model as results. Model API errors are retried or sent to a backup model, depending on their type. A tool timeout means the outcome is unknown, so retry automatically only when repeating the operation is safe.
- **Drift correction (4.5)**: Keywords, semantic similarity, and repeated actions reveal drift. Reflection, checkpoints, constraints, or a context reset can correct it.
- **Token budgets (4.6)**: Estimate usage before sending and leave room for output. Compact the history near the limit, and save key facts first. Three budget tiers limit single requests, tasks, and billing periods.
- **MiniHarness implementation (4.7)**: `RuntimeEngine` demonstrates a minimal event loop, and `HarnessApplication` adds permission checks, checkpoints, and retries. The runnable code is in `lab/mini_harness/runtime/` and `lab/mini_harness/application.py`.
- **Real-time control plane (4.8)**: Pauses, termination, and budget checks take effect at safe points between steps. Usage is saved with each checkpoint, and an error in an intervention handler counts as a refusal.

| Situation | Response |
|------|---------|
| Model API overload, rate limit, or timeout | Retry with backoff; if it still fails, use a backup model or report an error |
| Tool timeout | The outcome is unknown; retry only if repeating is safe, otherwise check the state first |
| Context overflow | Compress the history and retry once the request is smaller |
| Truncated response | Do not run its tools or treat it as the final answer |

The next chapter covers the tool layer: how tools are defined, registered, authorized, and executed.
