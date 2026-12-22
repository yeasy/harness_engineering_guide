# Chapter 2: Harness Architecture Overview

How do the subsystems introduced in Chapter 1 fit together in a working harness? This chapter explains which responsibilities share a layer, how the layers communicate, and where security checks belong.

It begins with a reference architecture of three layers and cross-cutting concerns, and uses it to compare OpenAI Codex, Claude Code, and OpenClaw. It then covers the execution layer, security and observability, and the interfaces between layers. The final section builds the code skeleton for MiniHarness.

## Chapter Outline

- 2.1: General Reference Architecture
- 2.2: Detailed Design of the Execution Layer
- 2.3: Safety and Observability Layers
- 2.4: Designing Interfaces Between Layers
- 2.5: Scaffolding MiniHarness
