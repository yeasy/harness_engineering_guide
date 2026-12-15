# Chapter 2: Harness Architecture Overview

How do the five subsystems introduced in Chapter 1 fit together in a working harness?

A reference architecture organizes the system into three layers with shared concerns. Implementations use different names and details, but the same division of responsibilities makes them easier to compare.

The chapter examines the design and interfaces of each layer. Three examples illustrate the trade-offs involved. OpenAI Codex prioritizes performance, Claude Code focuses on interactive tasks, and OpenClaw supports continuous autonomous operation.

Security and observability affect reliability across all three layers.

The final exercise builds a working project skeleton for MiniHarness.

Later chapters use this structure to develop the individual subsystems.

## Chapter Outline

- 2.1: General Reference Architecture
- 2.2: Detailed Design of the Execution Layer
- 2.3: Safety and Observability Layers
- 2.4: Designing Interfaces Between Layers
- 2.5: Scaffolding MiniHarness
