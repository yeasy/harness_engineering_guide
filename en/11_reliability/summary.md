## Chapter Summary

**A reliable agent system detects failures quickly, limits their impact, and hands over to people whatever it cannot resolve on its own.**

- **Observability (11.1)**: Metrics reveal anomalies, logs reconstruct events, and traces show where time goes. A `trace_id` links logs and traces. Calculate the error rate from requests or tool calls, and redact logs before writing them.
- **Feedback loops (11.2)**: The most severe factor sets the risk level. Someone other than the requester must approve high-risk actions, and an approval covers only the parameters shown and expires. Stop and pause instructions take effect at safe points.
- **Fault tolerance (11.3)**: From the outside in, the layers are retry, circuit breaker, bulkhead, and timeout. A timeout does not mean that nothing happened, so writes need an idempotency key. Multistep workflows recover through checkpoints and compensate through SAGA, and a failed compensation goes to a person.
- **Hallucination prevention (11.4)**: Check the parameters, then the structure and invariants of the output, then the evidence for each claim. One claim that contradicts the evidence rejects the whole answer. Labeled data sets the threshold for automatic approval.
- **MiniHarness in practice (11.5)**: `HarnessApplication` handles permissions, checkpoints, and retries. The outer layer adds only logs, traces, and metrics, so retries do not multiply across layers.

### Launch Checklist

- [ ] Logs and spans can be linked by `trace_id` and contain no sensitive information.
- [ ] Every external dependency has a timeout, a circuit breaker, and a concurrency limit.
- [ ] Retries happen at only one layer, and writes carry an idempotency key.
- [ ] High-risk actions require approval, and the executed parameters match what was approved.
- [ ] Checkpoints are stored outside the process, and crash recovery has been rehearsed.
- [ ] Failed compensations, open circuit breakers, and excessive error rates all trigger alerts.
- [ ] Labeled data supports the triggers for human review and the threshold for automatic approval.

The next chapter covers security mechanisms such as permissions and sandboxing.
