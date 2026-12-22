# Chapter 13: Evaluation and Quality Assurance

A tool call can pass every security check and still fail the task. The agent may choose the wrong tool, pass incorrect arguments, or follow a flawed plan. Production teams need **measurable quality criteria** alongside security controls.

This chapter examines how to evaluate agent systems systematically. The goal is to quantify performance at several levels:

- Step level: Is each tool call correct?
- Trajectory level: Is the sequence of tool calls efficient?
- Task level: Did the agent ultimately achieve the user's goal?

## Core Topics

1. **Evaluation methodology**: Design a rigorous evaluation framework and distinguish step evaluation from outcome evaluation.
2. **End-to-end testing**: Test agent systems in real-world scenarios.
3. **Benchmarking**: Use academic benchmarks (GAIA, WebArena, SWE-Bench).
4. **Continuous evaluation**: Monitor quality in production.
5. **Hands-on testing**: Build a complete test suite for MiniHarness.

## State of the Industry

In LangChain’s [State of Agent Engineering](https://www.langchain.com/state-of-agent-engineering) survey, 87% of teams run evaluations, but only 12% are very confident that they would quickly notice a quality regression in production. On February 17, 2026, NIST announced the [AI Agent Standards Initiative](https://www.nist.gov/news-events/news/2026/02/announcing-ai-agent-standards-initiative-interoperable-and-secure) to advance standards for agent interoperability, security, and identity.

## How to Use This Chapter

- Get started quickly: Skip to Section 13.2 to learn about the end-to-end testing framework.
- Establish a baseline: Section 13.3 explains how to reproduce academic benchmarks on your own system.
- Improve continuously: Section 13.4 shows how to monitor production quality and integrate observability tools.

## Chapter Outline

- 13.1: Harness Evaluation Methodology
- 13.2: End-to-End Testing Strategies
- 13.3: Benchmarking
- 13.4: Continuous Evaluation and Monitoring
- 13.5: Hands-On: Comprehensive Testing for MiniHarness

---

The next chapter explores future directions in harness engineering.
