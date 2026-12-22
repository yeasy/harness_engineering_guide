# Chapter 7: Model Integration and Output Governance

## Introduction

A model can be unavailable. It can also return incomplete JSON, a tool name that does not exist, or a call beyond the agent’s permissions. Executed directly, that output becomes a real action. The model integration layer sits between the model and the tools. It keeps a model available, then decides which output may reach a tool.

## Core Design Questions

1. **Model abstraction**: How can a single interface support multiple models, such as Claude, GPT, and DeepSeek?
2. **Output parsing**: How can the system safely extract and validate structured output from raw API responses?
3. **Quality assurance**: How can the system validate output before executing a tool call?
4. **Hallucination detection**: How can the system detect nonexistent tools and incorrect arguments and let the model correct them?
5. **Reasoning budget**: How can the system tell whether thinking pays off and cap the total cost of a session?

## Approaches Used by the Reference Systems

**OpenClaw** supports Claude, GPT, DeepSeek, Gemini, and Ollama and provides a model fallback chain.

**Claude Code** works exclusively with Claude and focuses on output quality and reasoning budget management.

## Chapter Outline

- 7.1: Model Abstraction Layer
- 7.2: Parsing Structured Output
- 7.3: Output Quality Gates
- 7.4: Detecting and Correcting Hallucinations
- 7.5: Managing Reasoning Budgets
- 7.6: Output Governance in MiniHarness
- Chapter Summary
