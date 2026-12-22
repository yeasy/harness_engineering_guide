## Chapter Summary

This chapter examined four aspects of building reliable agent systems: observability, feedback loops, fault tolerance patterns, and safeguards against hallucinations.

### Key Points

- **Observability**: Metrics reveal anomalies, logs reconstruct events, and traces locate latency and causes. A `trace_id` links all three. Calculate the error rate from requests or tool calls, not from the share of error logs. Redact logs before writing them.
- **Feedback loops**: The most severe factor sets the risk level, with no averaging. Low-risk actions run automatically, medium-risk actions ask the user, and high-risk actions need formal approval. Requesters cannot approve their own requests. An approval covers only the parameters the approver saw, and it expires. Stop and pause instructions take effect at safe points.
- **Fault tolerance patterns**: From the outside in, the layers are retry, circuit breaker, bulkhead, and timeout. Retry only transient failures. A timeout does not mean that nothing happened, so writes need an idempotency key. Multistep workflows recover through checkpoints and compensate through SAGA. A failed compensation needs a person.
- **Hallucination prevention**: Validate parameters before a call, verify structure and invariants afterward, and then check each claim against the evidence. One claim that contradicts the evidence rejects the whole answer. Labeled data sets the threshold for automatic approval.
- **MiniHarness in practice**: `HarnessApplication` handles permissions, checkpoints, and retries. The outer layer adds only logs, traces, and metrics, so retries do not multiply across layers.

### Example Reliability Targets

The following table shows how to define measurable targets. Set the actual values from business impact and historical data.

| Metric | Example Target | Measurement |
|------|--------|--------|
| Availability | 99.9% (about 1.4 minutes of downtime per day) | Successful requests / valid requests |
| Tool call success rate | >99.5% | Measure each tool separately, and distinguish business errors from infrastructure failures |
| End-to-end P99 latency | <10 seconds | From receiving the request to returning the final result |
| Mean time to recovery (MTTR) | <5 minutes | From the alert to restored service |
| Rate of claims that contradict evidence | Set by task risk | Label a sample by hand and report a confidence interval |

### Launch Checklist

- [ ] Logs, spans, and metrics can be linked by `trace_id` and contain no sensitive information.
- [ ] Every external dependency has a timeout, a circuit breaker, and a concurrency limit.
- [ ] Retries happen at only one layer, and writes carry an idempotency key.
- [ ] High-risk actions require approval, and the executed parameters match what was approved.
- [ ] Checkpoints are stored outside the process, and crash recovery has been rehearsed.
- [ ] Failed compensations, open circuit breakers, and excessive error rates all trigger alerts.
- [ ] Labeled data supports the triggers for human review and the threshold for automatic approval.

### Connections to Other Chapters

- Task orchestration in Chapter 8 relies on this chapter’s checkpoints and compensation.
- MCP tool calls in Chapter 9 need timeouts, circuit breakers, and error classification.
- Feature gates in Chapter 10 support gradual rollouts and fast rollbacks.
- The permission engine in Chapter 12 decides which actions need this chapter’s approval workflow.
- Chapter 13 explains how to build labeled datasets and evaluate reliability.
