# Chapter 3: Design Principles and Methodology

Five design principles guide the development of a production harness.

Claude Code, OpenClaw, and other agent systems apply these principles despite their architectural differences.

**Constraint-first design** sets limits before adding capabilities. Clear boundaries make an agent’s actions safer and more predictable.

**Verifiability** requires an audit trail that lets engineers inspect, replay, and verify operations. These records support compliance and troubleshooting.

**Progressive trust** moves an agent from close human supervision toward greater autonomy in observable, reversible steps.

**Design for failure** assumes that any step may fail. Planning the response in advance lets a system preserve essential functions when problems arise.

**Agent ergonomics** treats the agent as the user of the harness. In this approach, introduced by Dongxu Huang at QCon 2026, software and development tools provide clear instructions, prompt feedback, and standard interfaces that an agent can use without relying on human judgment.

Together, these principles help teams manage risk while keeping the system reliable and usable.

## Chapter Outline

- 3.1: The Constraint-First Principle
- 3.2: The Principle of Verifiability
- 3.3: The Principle of Progressive Trust
- 3.4: Designing for Failure
- 3.5: Principles of Agent Ergonomics
