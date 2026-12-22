## Appendix A: Glossary

This glossary lists the technical terms used throughout the book in alphabetical order.

### A

**Agent**: An autonomous system that can perceive its environment, make decisions independently, and take action. In this book, the term refers specifically to LLM-based agents that call tools.

**AgentBench**: A benchmark developed by Tsinghua University and other institutions to evaluate agents across 8 domains.

**Always-On Assistant**: An agent that runs for extended periods and maintains state and goals across sessions, typically woken by scheduled jobs or external events. OpenClaw uses automation jobs for scheduled wake-ups.

**Auto Mode Classifier**: The permission classifier that Claude Code Auto Mode uses to assess the risks of tool calls when running without prompting the user. It blocks actions that are irreversible, destructive, or outside the boundaries of the environment.

### B

**Backpressure**: A mechanism that protects a system when downstream processing cannot keep up with upstream production. The system throttles incoming work through a queue or pauses intake. Harnesses often use backpressure to control concurrent tool calls.

**Budget**: See Token Budget.

### C

**Capability**: A high-level function or set of permissions an agent exposes, typically backed by one or more tools, skills, or services. A capability describes what the system can do and is distinct from an individual executable call.

**Checkpoint**: Execution state saved to persistent storage, such as the progress and results of tool calls. After an interruption, an agent can resume from a checkpoint without repeating operations that have side effects.

**Circuit Breaker**: A fault-tolerance pattern modeled on electrical circuit protection. It automatically stops calls when consecutive failures reach a threshold, preventing cascading failures. MiniHarness has two implementations. `models/provider.py` provides model failover for `ModelSelectionEngine`, and `reliability/resilience.py` provides general-purpose fault tolerance.

**Claude Code**: Anthropic’s official agentic coding tool, with permission modes and rules, hooks, MCP integration, and an optional Bash sandbox.

**Composed Tool**: A high-level tool that combines multiple basic tools.

### D

**Dangerous Patterns**: Rules for recognizing high-risk commands, such as command blocklists and limits on inline interpreter execution. These rules miss some cases, so combine them with a command allowlist and a sandbox. See Section 12.3.

**Defense in Depth**: A security design that uses multiple layers of protection so that a failure in any one layer does not compromise the entire system.

**Drift Detection**: Monitoring an agent’s behavior during long-running tasks for deviations from the intended goal and correcting them when necessary. See Section 4.5.

**Dynamic Tool Discovery**: Querying and discovering available tools at runtime instead of loading a fixed set at startup. MCP supports `tools/list` queries and can signal changes to the tool list through `notifications/tools/list_changed`.

### E

**E2E Testing**: End-to-end testing of a complete workflow, from user input to final output.

**Emergent Behavior**: Unexpected system-level behavior in a multi-agent system that cannot be inferred from the behavior of any individual agent.

**Execution Harness**: Another term for a harness, often used to emphasize execution. It refers to the runtime infrastructure outside the LLM, including tool definitions, the runtime engine, security controls, and evaluation systems. The LLM itself is excluded. See Harness.

### F

**Fallback**: A strategy that switches to an alternate path when the primary path fails. Common uses include model selection (automatically switching to a backup model when the primary model is unavailable) and tool calling.

**Feature Gate**: A configuration switch that enables or disables a feature without redeployment. See Section 10.4.

### G

**GAIA**: A benchmark for general-purpose AI assistants developed by researchers at Meta, Hugging Face, and other institutions. It includes 466 questions across three difficulty levels.

**Guardrail**: A mechanism that checks and limits tool calls. Examples include dangerous command detection, argument constraints, and execution timeouts.

### H

**Harness**: The central concept of this book. The word *harness* originally referred to the reins and tack a rider used to control a spirited horse. In this book, a harness is the complete engineering infrastructure that surrounds a language model and turns its reasoning capabilities into a reliable, controllable, production-grade system.

**Heartbeat**: A mechanism that periodically wakes an agent to check for pending tasks. OpenClaw used this approach early on and has since replaced it with [automation jobs](https://docs.openclaw.ai/gateway/heartbeat).

### I

**Injection Attack**: An attack that uses malicious input to alter system behavior. Examples include prompt injection and command injection.

**Interoperability**: The ability of different frameworks and systems to work together.

### J

**JSON Schema**: A specification for describing the structure of JSON data. MCP and tool definitions use it extensively to declare tool parameter types and constraints.

### K

**Key Rotation**: The security practice of periodically replacing API keys or encryption keys to limit the impact of a compromised key.

### L

**LangChain**: An open-source agent framework that supports tool calling, memory management, chained reasoning, and other functions.

**Langfuse**: An open-source observability tool for monitoring agent execution and collecting metrics.

**LLM** (Large Language Model): A foundation model such as Claude, GPT, or Llama.

**Long-term Memory**: Persistent memory that spans sessions, as distinct from short-term context.

### M

**MCP** (Model Context Protocol): An open protocol initiated by Anthropic for integrating LLM applications with external tools, resources, and prompts. The current specification supports JSON-RPC 2.0 messages, stdio, Streamable HTTP, and other mechanisms.

**Mock Testing**: A testing approach that replaces real dependencies with mock objects. It is fast but may not accurately reflect real-world behavior.

**Multi-Agent System**: A system in which multiple agents collaborate to complete tasks.

### N

**NIST**: The U.S. National Institute of Standards and Technology, which launched the AI Agent Standards Initiative in 2026. The program is now called the SI Agent Standards Initiative.

**Null Hypothesis**: The default hypothesis in a statistical test, used to determine whether an improvement is statistically significant.

### O

**OpenClaw**: An open-source framework for autonomous agents, formerly known as Clawdbot. It is built around a Gateway and uses automation jobs to wake agents on a schedule. Created by Peter Steinberger, it is not an Anthropic project.

**Orchestration**: The coordination and control of multiple tools or agents.

### P

**Pareto Frontier**: The set of optimal solutions in a multi-objective optimization problem for which no objective can improve without worsening at least one other objective.

**Path Validation**: A check, made before file access, that the target lies inside an allowed directory. The implementation in this book has five layers: length, URL decoding, Unicode, platform-specific normalization, and realpath with a boundary check. See Section 12.4.

**PermissionMode**: The permission management mode in Claude Code. The modes are default (ask before editing files or running commands), acceptEdits (approve edits automatically), plan (research and propose a plan first), auto (a classifier reviews actions), dontAsk (deny calls that would prompt), and bypassPermissions (stop asking, with a few exceptions, for isolated environments only). See Section 12.2.

**Prompt Injection**: The use of malicious input to alter an LLM’s behavior and cause it to perform unintended actions.

### Q

**Quality Gate**: A mechanism that automatically checks model output against quality standards. If the output fails, the gate blocks it or triggers a retry. See Section 7.3.

### R

**Regression Test**: A test that checks whether a change degrades the performance of existing functionality.

**Reliability**: The probability that a system will complete a task correctly.

**Retrieval-Augmented Generation**: A method that combines information retrieval with text generation.

### S

**Sandbox**: An isolated execution environment that limits the damage a tool call can cause. Isolation can operate at the process, container, or VM level.

**Schema Validation**: Checking whether tool parameters conform to the defined schema.

**SOUL.md**: A file in an OpenClaw workspace that describes the agent’s voice, stance, and style and is loaded into the prompt for each session. It is a soft constraint that the runtime does not enforce. Operating rules belong in `AGENTS.md`, while tool policy, approvals, and sandboxing enforce permissions. See Section 3.1.5.

**Streaming**: Returning model output to the client incrementally, one token or event at a time. Streaming reduces time to first token and supports real-time feedback. See Section 4.3.

**Sub-Agent**: An agent created by a parent agent. The parent agent or the host application’s policies typically determine its permission boundaries. MCP’s HTTP authorization specification provides mechanisms such as OAuth 2.1, scopes, resource binding, and step-up authentication. It does not provide a general-purpose layer for delegating permissions to sub-agents.

**SWE-Bench**: A software engineering benchmark that uses 2,294 real GitHub issues to evaluate the ability to modify code.

### T

**Token Budget**: A limit on token consumption for a single task or conversation turn. It controls costs and prevents context window overflow. See Section 4.6.

**Token Efficiency**: The number of tokens consumed to complete a task. Fewer tokens indicate greater efficiency.

**Tool**: An executable unit that the runtime can invoke, such as an API call, a file operation, or code execution. One or more tools can support a capability.

**Tool Calling**: The process by which an LLM invokes tools based on its reasoning.

**Trajectory**: The sequence of tool calls an agent makes during execution.

**Trajectory-level Evaluation**: An assessment of the efficiency of a tool call sequence using metrics such as the optimality ratio and error recovery rate.

### U

**Unicode Normalization**: Converting different representations of Unicode characters to a consistent form to prevent Unicode-based path traversal.

**URL Encoding**: Encoding special characters in the form %xx. Attackers may exploit this encoding for path traversal.

### V

**Vector Store**: A database that stores text embedding vectors and supports semantic similarity searches. It is a core component of long-term agent memory and RAG systems.

### W

**WebArena**: A web automation benchmark developed by CMU researchers that includes 812 realistic website tasks.

**Whitelist**: A list of permitted operations or resources. Everything else is denied, so a missing entry does not let something through, as it would with a blocklist.

### X

**XSS** (Cross-Site Scripting): An attack that harnesses must guard against when agents generate HTML content or interact with web pages.

### Y

**YOLO Mode**: An informal name in Claude Code for running with the `--dangerously-skip-permissions` flag, which starts bypassPermissions mode. Auto Mode is different: a classifier reviews actions.

### Z

**Zero-Knowledge Proof**: A way to prove that a statement is true without disclosing the underlying information. It can prove that a tool computed its result correctly, but not that its input data was true.
