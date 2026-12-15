## Chapter Summary

This chapter examined four aspects of building reliable agent systems: observability, feedback loops, fault tolerance patterns, and safeguards against hallucinations.

### Key Concepts

#### 11.1 Observability Framework

**Three pillars**:

1. **Metrics**: Counters, gauges, and histograms

   - Tool call metrics: Success rate, latency, and token usage
   - System metrics: Throughput, error rate, and resource usage

2. **Logs**: Structured logging

   - JSON format for easy parsing
   - Contextual information (agent_id, trace_id)
   - Log levels (DEBUG/INFO/WARNING/ERROR/CRITICAL)

3. **Traces**: Distributed tracing

   - A trace ID tracks a single request.
   - Spans record operations and timing.
   - Traces support nesting and causal relationships.

#### 11.2 Feedback Loops

**Human-in-the-loop (HITL) pattern**:

- Require approval before an agent makes a major decision.
- Build approval workflows.
- Verify and escalate permissions.

**Collecting user feedback**:

- First-order feedback: Direct ratings and comments from users
- Second-order feedback: Feedback inferred from metrics and logs
- Learning: Use feedback to improve the system.

**Permission explainer**:

- The LLM generates a description of the risks.
- The explainer tells users why approval is necessary.

#### 11.3 Fault Tolerance Patterns

**Four patterns**:

1. **Circuit Breaker**

   - Failure detection: Consecutive failures open the circuit.
   - Fast failure: Once the circuit opens, calls immediately return an error.
   - Automatic recovery: Periodically attempt to reconnect.

2. **Bulkhead**

   - Resource isolation: Assign separate thread pools to different tools.
   - Fault isolation: A failure in one tool does not affect the others.

3. **Timeout**

   - Tool timeout: Limit the duration of a single tool call.
   - Task timeout: Limit the duration of an entire task.
   - Agent timeout: Limit the duration of an entire session.

4. **Retry**

   - Exponential backoff: 1 second → 2 seconds → 4 seconds
   - Idempotency: Ensure that repeating an operation is safe.
   - Limit: Retry at most N times.

**Usage example**:

```python
@circuit_breaker(failure_threshold=5)
@retry(max_attempts=3, backoff="exponential")
@timeout(seconds=30)
async def call_tool(tool_name, args):
    return await registry.call_tool(tool_name, args)
```

#### 11.4 Safeguards Against Hallucinations

**Hallucination detection**:

- Tool verification: Call actual tools to verify outputs.
- Consistency checks: Ask the same question multiple times.
- Confidence assessment: Assess the confidence the LLM reports in its output.
- External verification: Compare outputs against real-world data.

**Safeguards**:

1. **Detection**: Identify potential hallucinations.
2. **Flagging**: Mark uncertain outputs.
3. **Fallback**: Switch to a more conservative model.
4. **Human review**: Route high-risk outputs to a human reviewer.

**Implementation example**:

```python
async def verify_tool_call(tool_name, arguments, result):
    # 1. Query again using a different prompt.
    # 2. If the results differ, flag the result as low confidence.
    # 3. If the operation is high risk, request human approval.
    pass
```

#### 11.5 Improving MiniHarness Reliability

The implementation provides a complete set of reliability safeguards, including:

- Full observability (metrics, logs, and traces)
- Basic fault tolerance patterns (retries and timeouts)
- Tool call verification
- Human approval workflows

### Production Targets for Reliability Metrics

| Metric | Target | Measurement Method |
|------|--------|--------|
| Availability | 99.9% | Uptime statistics |
| MTBF | >1000 hours | Failure log analysis |
| MTTR | <5 minutes | Time from failure to recovery |
| Error Rate | <0.1% | Proportion of requests that fail |
| Tool Success Rate | >99.5% | Count of successful tool calls |
| P99 Latency | <10 seconds | Latency percentiles |
| Hallucination Rate | <1% | Proportion of outputs containing hallucinations |

### Design Checklist for Fault-Tolerant Systems

#### Observability

- [ ] Collect key metrics (latency, success rate, and cost).
- [ ] Use structured logging (JSON format).
- [ ] Implement distributed tracing (propagate trace_id throughout each request).
- [ ] Provide real-time dashboards.

#### Fault Tolerance

- [ ] Protect critical services with circuit breakers.
- [ ] Isolate failures with bulkheads.
- [ ] Set appropriate timeouts.
- [ ] Retry with exponential backoff.

#### Feedback Mechanisms

- [ ] Require approval for high-risk operations.
- [ ] Provide a user feedback mechanism.
- [ ] Set up automated alerts.
- [ ] Conduct postmortems.

#### Safeguards Against Hallucinations

- [ ] Verify outputs with tools.
- [ ] Confirm important decisions multiple times.
- [ ] Assess confidence.
- [ ] Define when to trigger human review.

### Connections to Other Chapters

- ← Feature gates from Chapter 10 control fault tolerance policies.
- ← The reliability of MCP tools in Chapter 9 depends on fault-tolerant design.
- ← Task orchestration in Chapter 8 must account for failure recovery.

### Frequently Asked Questions

#### Q1: How do you balance rapid iteration with system stability?

**Answer**:

1. Use feature gates for gradual rollouts.
2. Start with 1% of users.
3. Define clear conditions for automatic rollback.
4. Monitor changes in key metrics.

#### Q2: How common are hallucinations? How do you know when human review is necessary?

**Answer**:

- The production target in this chapter is a hallucination rate of <1%.
- Set a 0% tolerance for high-risk operations such as deletions and funds transfers.
- For low-risk operations such as queries, a rate of <0.5% may be acceptable.

#### Q3: How should you design a retry policy?

**Answer**:

- Cap retries at 3–5.
- Use exponential backoff with delays of 1, 2, 4, and 8 seconds.
- Do not retry certain errors, such as invalid arguments.
- Add random jitter to prevent a thundering herd.

### Further Development

#### Short-Term Improvements

1. Implement a full circuit breaker.
2. Adapt retry policies to the type of failure.
3. Use intelligent fallback to select a less expensive model.
4. Detect anomalies using unsupervised methods.

#### Long-Term Plans

1. AIOps (AI for IT operations): Automate failure diagnosis and recovery.
2. Chaos engineering: Periodically inject faults to rehearse failure response.
3. Zero trust: Assume that any component can fail.
4. Self-healing systems: Automate recovery and optimization.

### Chapter Recap

Together, these four areas provide the reliability safeguards for an agent system.

Key outcomes:

- Comprehensive observability makes problems visible.
- Feedback loops keep humans in control.
- Fault tolerance patterns improve the system’s ability to withstand failures.
- Checks for hallucinations help catch inaccurate output.

The following production targets summarize these requirements.

- 99.9% availability (average downtime <1.5 minutes per day)
- Tool call success rate >99.5%
- Hallucination rate <1%

These safeguards allow the harness to operate safely in production and continue serving requests even when some components fail.

These safeguards build on the orchestration architecture in Chapter 8, the tool integrations in Chapter 9, and the production optimizations in Chapter 10.
