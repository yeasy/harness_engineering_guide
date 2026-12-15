## Chapter Summary

Evaluating agents at several levels helps teams distinguish mistakes in individual steps from failures of the overall task.

### Key Takeaways

#### 1. A Three-Level Evaluation Architecture

Evaluate agent systems at three levels: **step, trajectory, and task**.

- **Step level**: Accuracy of individual tool calls (tool selection, argument correctness, execution success)
- **Trajectory level**: Efficiency of tool call sequences (optimality ratio, error recovery rate, repetition rate)
- **Task level**: Achievement of the final goal (success rate, execution time, token efficiency, cost)

Each level supports the next. Accurate steps enable efficient trajectories, and optimizing trajectories helps ensure task success.

#### 2. Trade-offs Between Mock Tests and Tests with Real Dependencies

- **Mock tests**: Fast and highly deterministic. They make problems easy to isolate and work well for iterative development.
- **Tests with real dependencies**: Closely reflect actual conditions and can uncover problems that mocks miss. They work well for acceptance testing.

**Best practice**: Use mocks for fast feedback during development and test with real dependencies before release.

#### 3. Standardizing Benchmarks

Four major academic benchmarks emphasize different capabilities:

| Benchmark | Focus | Task Count | Difficulty |
|-----|-----|-------|------|
| GAIA | Reasoning and tool use | 466 | Three levels |
| WebArena | Web automation | 812 | Real websites |
| SWE-Bench | Code changes | 2294 | Real GitHub issues |
| AgentBench | Evaluation across multiple domains | 8 environments | Simulated work scenarios |

Reproducing these benchmarks on your own system provides an objective measure of agent capabilities. NIST’s 2026 standardization initiative will further align evaluation methods.

#### 4. Continuous Monitoring in Production

Real-time monitoring covers three areas:

- Quality metrics: Success rate, error recovery rate, execution time
- Anomaly detection: Use statistical methods such as Z-scores to detect performance degradation automatically.
- A/B testing: Use statistical methods to determine whether system improvements significantly outperform the baseline.

Tools such as Langfuse and Prometheus help provide comprehensive observability.

#### 5. A Complete Test Suite

MiniHarness tests fall into four layers:

1. Unit tests: Verify individual modules such as path validation and command detection in isolation.
2. Integration tests: Verify how modules work together, including permission workflows and guardrail integration.
3. End-to-end tests: Verify complete workflows.
4. Performance benchmarks: Verify performance metrics such as latency and throughput.

### Choosing an Evaluation Framework

Choose evaluation methods that fit the project phase:

```mermaid
flowchart LR
    A["Development"] --> B["Iteration"]
    B --> C["Acceptance"]
    C --> D["Production"]

    A --> A1["Mock tests"]
    A --> A2["Unit tests"]
    A --> A3["Regression baseline"]

    B --> B1["E2E tests"]
    B --> B2["Performance tests"]
    B --> B3["Regression checks"]

    C --> C1["Benchmarks"]
    C --> C2["User testing"]
    C --> C3["A/B testing"]

    D --> D1["Continuous monitoring"]
    D --> D2["Anomaly detection"]
    D --> D3["Cost analysis"]

    style A fill:#fff9c4
    style B fill:#c8e6c9
    style C fill:#bbdefb
    style D fill:#f8bbd0
```

### Common Evaluation Pitfalls

#### Pitfall 1: Looking Only at Task Success Rates

**Problem**: Success rates are high, but each task consumes so many tokens that costs become prohibitive.
**Recommended approach**: Use a weighted score that balances success rate, efficiency, and cost.

#### Pitfall 2: Relying on Human Ratings Instead of Automation

**Problem**: Human ratings are highly subjective, difficult to scale, and hard to use for continuous monitoring.
**Recommended approach**: Establish automated metrics first. Reserve human ratings for dimensions that are difficult to evaluate automatically.

#### Pitfall 3: Overlooking Differences Between Production and Development

**Problem**: The system performs well during development but slows down in production because of cold starts, real traffic, and other factors.
**Recommended approach**: Set up dedicated monitoring and alerts for production.

#### Pitfall 4: Relying Too Heavily on Benchmarks

**Problem**: A system optimized for benchmark scores performs poorly in real-world scenarios (benchmark overfitting).
**Recommended approach**: Use benchmarks to establish a baseline, then adjust the weights to reflect business KPIs.

### Evaluation Costs

| Evaluation Method | Cost | Time | Accuracy |
|--------|-----|-----|------|
| Mock tests | Low | Fast (seconds) | Medium |
| E2E tests | Medium | Moderate (minutes) | High |
| Real API calls | High | Slow (seconds per call) | Highest |
| Benchmarks | Medium | Moderate (hours) | High |
| Continuous monitoring | Medium | Real time | High |

**Cost optimization**: Combine mocks with a sample of real calls to control overall costs.

### Connections to AI Research

Academic research and engineering practice form a feedback loop:

```mermaid
flowchart TD
    A["<b>Researchers propose new benchmarks</b><br/>GAIA, WebArena"] --> B["<b>Engineers adopt the evaluation methods</b><br/>Reproduce the benchmarks"]
    B --> C["<b>Identify system weaknesses</b><br/>Analyze failures"]
    C --> D["Improve algorithms or frameworks"]
    D --> E["Reevaluate performance"]
    E --> F["Publish results to advance research"]
    F -->|Next cycle| A

    style A fill:#e3f2fd
    style C fill:#ffebee
    style D fill:#e8f5e9
    style F fill:#f3e5f5
```

The evaluation methods in this chapter cover the engineering side of this loop.

### Production Readiness Checklist

Before deployment, verify the following:

- [ ] Evaluation metrics are in place for all three levels.
- [ ] Test cases are ready for both mocks and real dependencies.
- [ ] The performance baseline has been validated against at least one academic benchmark.
- [ ] Real-time monitoring and anomaly alerts are in place.
- [ ] An A/B testing framework has been designed to validate improvements.
- [ ] Test coverage is ≥80%.
- [ ] Performance benchmarks are tracked separately.
- [ ] A process is in place to collect user feedback.
- [ ] A response plan is ready for performance degradation.
- [ ] Evaluation and optimization cycles run regularly.

---

Chapter 13 presented a systematic approach to answering the question “How do we measure how well a system performs?” The next chapter explores the future of harness engineering.
