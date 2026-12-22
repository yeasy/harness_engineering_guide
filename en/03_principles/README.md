# Chapter 3: Design Principles and Methodology

This chapter presents five principles for designing a production harness. Claude Code, OpenClaw, and other agent systems have different architectures, but all of them apply these principles in some form.

**Constraint-first design** decides what an agent must not do before adding capabilities, which makes its behavior safer and more predictable.

**Verifiability** requires operations that can be audited, traced, and replayed for compliance reviews and troubleshooting.

**Progressive trust** moves from human control to autonomy one level at a time. Every change needs evidence and can be reversed.

**Design for failure** assumes that any step may fail and plans the response in advance, so the system can degrade or recover when something goes wrong.

**Agent ergonomics** treats the agent as the user of software and tools, providing clear instructions, prompt feedback, and consistent interfaces. Dongxu Huang discussed the concept in a talk at QCon 2026.

## Chapter Outline

- 3.1: The Constraint-First Principle
- 3.2: The Principle of Verifiability
- 3.3: The Principle of Progressive Trust
- 3.4: Designing for Failure
- 3.5: Principles of Agent Ergonomics
