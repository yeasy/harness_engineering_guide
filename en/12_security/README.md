# Chapter 12: Harness Security

Agents interact with external systems through tool calls. A malicious call can expose data, damage a system, or grant an agent additional privileges. **Harness security** focuses on detecting and blocking dangerous operations at runtime.

This chapter complements the [*AI Security Guide*](https://baohua.ai/books/ai_security_guide/en/). AI security research focuses on model alignment and defenses against prompt injection. Harness security focuses on operating system–level safeguards, including path validation, permission controls, sandbox isolation, and detection of dangerous commands. Agent systems need these safeguards as they move from the lab to production.

## Core Topics

1. **Threat model**: Security threats specific to harnesses that distinguish them from general-purpose AI systems.
2. **Permissions and sandboxing**: Layered isolation strategies ranging from processes to virtual machines.
3. **Tool call guardrails**: Automatic detection and blocking of dangerous operations.
4. **Path validation**: The most complex and critical safeguard. It must address multiple attack vectors, including URL encoding, Unicode, and symbolic links.
5. **Hands-on integration**: Integrating all safeguards into MiniHarness.

## Related Implementations

- **Claude Code**: Permission modes (default, acceptEdits, plan, auto, dontAsk, bypassPermissions), allow/deny rules for tools, organization-wide policies, and safeguards against dangerous commands.
- **OpenClaw**: A three-tier permission system (deny/allowlist/full), behavioral constraints in SOUL.md, and Docker container sandboxes.

## How to Read This Chapter

- Quick start: Read Sections 12.3 and 12.4 to understand the core safeguards.
- In-depth study: Start with Section 12.1 for a comprehensive view of the threat landscape.
- Hands-on implementation: Skip to Section 12.5 to integrate the security layer into MiniHarness.

## Chapter Outline

- 12.1: Harness-Layer Security Threat Model
- 12.2: Permission Systems and Sandbox Design
- 12.3: Tool Call Guardrails
- 12.4: Path Validation and Injection Prevention
- 12.5: Hands-On: Integrating the MiniHarness Security Layer

---

The next chapter covers evaluation and quality assurance to determine whether the security safeguards work as intended.
