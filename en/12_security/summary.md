## Chapter Summary

Harness security assumes that the model can make mistakes or be misled, and relies on permissions, guardrails, path validation, and sandboxes to limit what tool calls can do.

- **Threat model (12.1)**: Scored by impact and likelihood, malicious tool calls and path traversal rank highest. Indirect prompt injection can arrive through web pages, email, and messages from other agents, and it affects later sessions once it reaches long-term memory.
- **Permissions (12.2)**: Determine who has decision authority first, then use risk to set the degree of human involvement. Deny unregistered tools by default, apply approvals only to identical arguments, and never let a subagent exceed its parent's permissions.
- **Sandboxes (12.2.3)**: `setrlimit` limits resource usage but does not isolate files or the network. Containers share the host kernel. Virtual machines provide the strongest isolation at the highest cost.
- **Guardrails (12.3)**: Parse the command structure, check the command that each segment actually runs, and reject syntax you cannot evaluate. Blocklists miss cases such as `find -delete` and script files. For a dependable boundary, use a command allowlist and a sandbox.
- **Path validation (12.4)**: Normalize the path, resolve it with `realpath`, check the boundary, and execute with the validated path. Validation cannot detect hard links. If a directory can be modified concurrently, combine validation and opening into one step.
- **MiniHarness implementation (12.5)**: `SecureToolExecutor` runs permission decisions, command guardrails, path validation, and user approval in order. Command and path checks apply only to tools with fixed names, so validate newly added MCP tools separately.

Before deployment, confirm at least the following:

- [ ] Every tool call goes through a permission decision, and unregistered tools are denied by default.
- [ ] Every path argument is validated, including arguments to MCP tools.
- [ ] Commands run in a container or stronger isolation, with a timeout.
- [ ] The audit log records every allow and deny decision with its reason, and sensitive data is redacted.
- [ ] Guardrails and path validation have been tested against the bypasses described in this chapter.

### Further Reading

- OWASP Top 10 for Agentic Applications 2026: https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/
- OWASP Top 10 for LLM Applications 2026: https://genai.owasp.org/top-10-for-llm-applications-2026/
- OWASP Path Traversal: https://community.owasp.org/attacks/Path_Traversal
- Linux Capabilities: https://man7.org/linux/man-pages/man7/capabilities.7.html
- AppArmor Security Profiles: https://gitlab.com/apparmor/apparmor/-/wikis/home
- Kubernetes Security: https://kubernetes.io/docs/concepts/security/
- NIST AI Risk Management Framework: https://www.nist.gov/itl/ai-risk-management-framework

The next chapter covers evaluation and quality assurance, including how to verify that agents behave as expected.
