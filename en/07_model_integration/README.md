# Chapter 7: Model Integration and Output Governance

## Introduction

The model integration layer connects an agent system to an LLM. Weaknesses at this boundary can cause several problems.

- Hallucinations (false information in the output)
- Performance problems (excessive reasoning and wasted tokens)
- Security risks (uncontrolled output)
- Compatibility problems (difficulty supporting multiple models)

This chapter explains how to switch models, parse outputs, apply quality gates, and detect hallucinations while keeping model integration reliable and efficient.

## Core Design Questions

1. **Model abstraction**: How can a single interface support multiple models, such as Claude, GPT, and DeepSeek?
2. **Output parsing**: How can the system safely extract and validate structured output from raw API responses?
3. **Quality assurance**: How can the system validate output before executing a tool call?
4. **Hallucination detection**: How can the system detect and prevent attempts by an agent to call nonexistent tools or generate incorrect arguments?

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

The model integration layer is the last line of defense for agent reliability.
