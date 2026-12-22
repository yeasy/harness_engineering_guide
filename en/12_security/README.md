# Chapter 12: Harness Security

Agents operate external systems through tool calls. A mistaken or malicious call can expose data, damage a system, or escalate privileges. **Harness security** covers how to detect and block dangerous operations at runtime and limit their effects.

This chapter complements the [*AI Security Guide*](https://baohua.ai/books/ai_security_guide/en/). That book focuses on model alignment and defenses against prompt injection, while this chapter focuses on permission controls, sandbox isolation, dangerous command detection, and path validation.

## Core Topics

1. **Threat model**: Eleven threat categories at the harness layer and their priorities.
2. **Permissions and sandboxing**: Layered isolation strategies ranging from processes to virtual machines.
3. **Tool call guardrails**: Automatic detection and blocking of dangerous operations.
4. **Path validation**: Handling escapes through URL encoding, Unicode, and symbolic links, and the limits of validation.
5. **Hands-on integration**: Chaining permission decisions, guardrails, path validation, and user approval in MiniHarness.

## Related Implementations

- **Claude Code**: Six permission modes, deny/ask/allow rules, organization-wide policies, critical path protection, and an optional Bash sandbox.
- **OpenClaw**: A command execution policy (deny/allowlist/ask/auto/full) with approvals, and optional sandbox backends such as Docker. `SOUL.md` affects only tone and behavioral tendencies and is not a security mechanism (see Section 3.1.5).

## How to Read This Chapter

- Quick start: Read Sections 12.3 and 12.4 to understand the core safeguards.
- Systematic study: Start with Section 12.1 and read in order.
- Hands-on implementation: Skip to Section 12.5 to integrate the security layer into MiniHarness.

## Chapter Outline

- 12.1: Harness-Layer Security Threat Model
- 12.2: Permission Systems and Sandbox Design
- 12.3: Tool Call Guardrails
- 12.4: Path Validation and Injection Prevention
- 12.5: Hands-On: Integrating the MiniHarness Security Layer

---

The next chapter covers evaluation and quality assurance to determine whether the security safeguards work as intended.
