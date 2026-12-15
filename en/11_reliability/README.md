# Chapter 11: Fault Tolerance and Reliability Engineering

## Introduction

An agent must perform well in normal operation, but its behavior under failure matters even more. This chapter explains how to design and build agent systems that tolerate faults and recover.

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

- ← The configuration system from Chapter 10 controls fault tolerance policies
- → This is the last chapter on functionality. It sets the stage for evaluation and future directions

## Measuring Reliability

Before discussing specific techniques, we need to define reliability targets:

| Metric | Definition | Production Target |
|------|------|--------|
| Availability | System uptime / total time | 99.9% |
| MTBF (mean time between failures) | Time between failures | >1,000 hours |
| MTTR (mean time to recovery) | Average time to repair | <5 minutes |
| Error Rate | Proportion of requests that fail | <0.1% |
| P99 Latency | Time within which 99% of requests complete | <10 seconds |

## Learning Path

Work through the sections in order:

1. 11.1 Establish a foundation for observability
2. 11.2 Design feedback mechanisms
3. 11.3 Implement fault tolerance
4. 11.4 Guard against hallucinations
5. 11.5 Integrate these safeguards into MiniHarness
