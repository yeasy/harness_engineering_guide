# Chapter 11: Fault Tolerance and Reliability Engineering

## Introduction

An agent system must complete tasks in normal operation and also limit the damage and recover when something fails. This chapter covers the design and implementation.

### Real-World Failure Scenarios

In production, a harness can encounter several kinds of failures:

1. **Tool call failures**

   - API timeouts
   - Rate limiting
   - Permission errors
   - Outages affecting some servers

2. **LLM service failures**

   - API unavailability
   - Context length limits exceeded
   - Quota exhaustion

3. **Data and resource failures**

   - Lost database connections
   - Out-of-memory errors
   - Insufficient disk space

4. **Logic failures**

   - LLM hallucinations
   - Infinite loops
   - Deadlocks

### Key Questions

1. **How do we make the system observable?** How can we tell what the system is doing and whether something has gone wrong?
2. **How do we provide feedback?** How can humans intervene when an agent makes a dangerous decision?
3. **How do we build in fault tolerance?** How can the system keep working when one module fails?
4. **How do we guard against hallucinations?** How can we detect and prevent incorrect LLM output?

## Chapter Outline

- 11.1 Observability Framework
- 11.2 Designing Feedback Loops and Human-Agent Collaboration
- 11.3 Fault Tolerance Patterns and System-Level Recovery
- 11.4 Engineering Practices for Guarding Against Hallucinations
- 11.5 Hands-On: Adding Reliability Safeguards to MiniHarness

### Connections to Other Chapters

- Task orchestration in Chapter 8 relies on this chapter’s checkpoints and compensation
- MCP tool calls in Chapter 9 need timeouts, circuit breakers, and error classification
- Configuration and feature gates in Chapter 10 adjust fault tolerance policies and support fast rollbacks
- The permission engine in Chapter 12 decides which actions need this chapter’s approval workflow
- Chapter 13 explains how to build labeled datasets and evaluate reliability

## Measuring Reliability

Before discussing specific techniques, set measurable targets. The values below are only examples. Base actual targets on business impact and historical data:

| Metric | Definition | Example Target |
|------|------|--------|
| Availability | Successful requests / valid requests | 99.9% |
| Tool call success rate | Measured per tool, with business errors separated from infrastructure failures | >99.5% |
| End-to-end P99 latency | The time from receiving a request to returning the final result that 99% of requests stay within | <10 seconds |
| MTBF (mean time between failures) | Average operating time between two failures | >1,000 hours |
| MTTR (mean time to recovery) | Average time from the alert to restored service | <5 minutes |
| Rate of claims that contradict evidence | From a sample labeled by hand, with a confidence interval | Set by task risk |

If the measurement period includes 1,000 valid requests, at most one can fail for availability to reach 99.9%. Measured by uptime each day, the same target allows about 1.4 minutes of downtime per day. Do not mix the two definitions.

## Learning Path

Read the sections in order. Establish observability first, then add feedback, fault tolerance, and safeguards against hallucinations, and finally integrate them into MiniHarness.
