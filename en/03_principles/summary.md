## Chapter Summary

**A harness should first limit what an agent can do, then make every step traceable, relax permissions based on performance, and prepare a way to recover from failure.**

- **Constraint-first design (3.1)**: Set boundaries for permissions, operations, time, and data before adding capabilities. Prefer allowlists, and treat missing information as a failed check. Constraints in a prompt only influence the model, so the runtime must enforce any limit that has to hold.
- **Verifiability (3.2)**: Operation logs record what happened, execution traces record cause and effect, and replay checks whether results stay the same. Replays reuse recorded output for model steps and run tool steps again only in an isolated environment.
- **Progressive trust (3.3)**: Six levels lead from human execution to autonomy. Promotion needs supporting data and human confirmation, while demotion is automatic. After a security incident, the agent can keep at most Ask First. Statistics start over after every level change.
- **Designing for failure (3.4)**: Retry transient failures, fall back on permanent ones, isolate partial ones, and use a circuit breaker for cascading ones. Retries and resumed workflows can both run a step twice, so steps with side effects must be idempotent.
- **Agent ergonomics (3.5)**: Give agents consistent interfaces and compact information. Replace copied human procedures with risk-based constraints, and keep human confirmation for high-risk operations.

The next chapter explains how the runtime implements the agent loop, state management, and error recovery.
