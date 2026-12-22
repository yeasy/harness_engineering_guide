## Chapter Summary

**Model output is only a request to act. It must be parsed, validated, and authorized before it becomes an action.**

- **Model abstraction (7.1)**: A provider interface unifies model calls, and circuit breakers with a fallback chain avoid failing models. When a model you have not evaluated takes over, withdraw automatic approval and external execution at the same time.
- **Output parsing (7.2)**: In a stream, accumulate argument JSON until the content block ends, and return only after the whole message arrives. Raise an error on incomplete arguments, truncation, or refusal instead of continuing with empty arguments.
- **Quality gates (7.3)**: Six layers check format, tool existence, arguments, business logic, permissions, and injection patterns in order. The first failure stops the call, and a call that needs approval does not pass on its own. When planning, generation, and evaluation are separate, the evaluator never sees the generation process, and only an explicit pass counts.
- **Hallucination detection (7.4)**: Check tool names, parameters, and facts in order, return corrections to the model as a tool error, and check the new call again.
- **Reasoning budgets (7.5)**: Thinking tokens are billed at the output rate. Adjust the work with `effort`, cap the total with a session budget, and compare pass rates and cost per success with local evaluations.
- **MiniHarness implementation (7.6)**: Runnable code for model abstraction, parsing, quality gates, and hallucination detection is in `lab/mini_harness/models/`.

The next chapter covers orchestrating multiple steps and multiple agents.
