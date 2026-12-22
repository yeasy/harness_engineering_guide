## Chapter Summary

The model integration layer calls the model. The output governance layer checks what the model returns before any tool runs.

- **Model abstraction (7.1)**: A provider interface unifies model calls, and circuit breakers with a fallback chain handle failures. When a less capable model takes over, restrict automatic approval and external execution at the same time.
- **Output parsing (7.2)**: Parse text, tool calls, and thinking blocks by type. In a stream, accumulate argument JSON until the content block ends. Raise an error on incomplete arguments or truncated responses instead of continuing with empty arguments.
- **Quality gates (7.3)**: Six layers check format, tool existence, arguments, business logic, permissions, and injection patterns in order. The first failure stops the call. The policy decision service from Chapter 12 decides permissions, and a call that needs user approval does not pass on its own.
- **Separate planning, generation, and evaluation (7.3)**: The evaluator sees only the requirements, criteria, and output, and it replies in a structured format. An unparsable reply counts as a failure.
- **Hallucination detection (7.4)**: Check tool names, parameters, and facts in order, and return corrections to the model. Check the model's new reply again.
- **Reasoning budgets (7.5)**: Thinking tokens are billed at the output rate. Adjust the work with `effort`, cap the total with a session budget, and compare pass rates and cost per success with local evaluations.
- **MiniHarness implementation (7.6)**: Runnable code for model abstraction, parsing, quality gates, and detection is in `lab/mini_harness/models/`.

**Reading paths**: For a quick start, read 7.1, 7.2, 7.3, and 7.6. For cost and quality, read 7.4 and 7.5.

Task orchestration (Chapter 8) and reliability engineering (Chapter 11) both build on this layer.
