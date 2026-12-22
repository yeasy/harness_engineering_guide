## Chapter Summary

**The model proposes actions, and the harness determines whether they can run safely and reliably. Together they determine how an agent performs.**

- **From model to agent (1.1)**: Agent = LLM + Harness. The model handles reasoning. The harness handles action, memory, and safety.
- **Scope of responsibility (1.2)**: The harness covers tool integration, permission management, execution verification, state management, and auditing. Domain reasoning belongs to the model, and business logic belongs to the application layer. A model’s request may stem from a misunderstanding, a hallucination, or prompt injection, so even well-formed requests from trusted identities need checking.
- **System components (1.3)**: The five core subsystems are the runtime engine, tool layer, memory subsystem, model integration and output governance, and orchestration engine. The security and observability layers span all of them.
- **Harness and model (1.4)**: Changing only the harness can clearly raise benchmark scores for the same model. Validation and retries limit the accumulation of errors, to the extent that validation is accurate and failures are independent. Hold other conditions fixed and use the same tasks when comparing options.
- **MiniHarness (1.5)**: The companion project implements each subsystem in Python, chapter by chapter.

The next chapter introduces a reference architecture for harnesses and explains the responsibilities and interfaces of each layer.

If you are new to agents, start with [Agentic AI Guide](https://baohua.ai/books/agentic_ai_guide/en/).
