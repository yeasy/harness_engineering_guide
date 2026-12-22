## Chapter Summary

This chapter examined security threats to harness systems and strategies for defending against them.

### Key Takeaways

#### 1. Threat Landscape

Harness systems face eleven major categories of threats. **Malicious tool calls** and **path traversal** pose the greatest risks. Threats arise from unexpected LLM behavior and, to an even greater extent, from the complexity of tool execution environments.

**Eleven threat categories**: malicious tool calls, path traversal, privilege escalation, sandbox escape, hijacking through prompt injection, credential leakage, resource exhaustion, model supply chain attacks, indirect prompt injection, abuse of trust between agents, and memory poisoning.

#### 2. Permissions and Sandboxing

Permission decisions and sandbox isolation address two dimensions of defense in depth:

- **Permissions** determine whether an operation may run.
- **Sandboxes** limit the damage an operation can cause.

Claude Code combines its default, acceptEdits, plan, auto, dontAsk, and bypassPermissions modes with allow/deny rules for tools. OpenClaw's three permission levels (deny/allowlist/full) suit autonomous agents. The best practice is to make **adaptive, risk-based permission decisions**.

Sandbox isolation grows stronger and more expensive as it moves from the process level (setrlimit) → container level (Docker) → VM level (Firecracker).

#### 3. Tool Call Guardrails

Three layers of guardrails help prevent dangerous operations:

1. Dangerous command detection: Parse the command structure, check the command each pipeline segment actually runs, and reject syntax that cannot be judged.
2. Constraint enforcement: Enforce read-only access, argument ranges, and timeouts.
3. Audit logging: Record all security decisions.

#### 4. Path Validation

Path traversal is easy to attempt and poses a serious threat, making it a priority for protection. Five successive layers address it:

| Layer | Attack Vector | Defense |
|----|-----------|--------|
| 1 | Buffer overflow | Length check |
| 2 | Multiple layers of encoding | Iterative URL decoding |
| 3 | Unicode normalization | NFC normalization; reject compatibility separators |
| 4 | Platform-specific behavior | Standardize slashes and remove ./ |
| 5 | Symbolic links, .. | realpath + boundary check |

Layer 5 is critical. Use `realpath()` to resolve the path against the actual file system, then use `commonpath()` to verify that the resolved path falls within the base directory. Comparing string prefixes is not enough.

#### 5. Hands-On Integration

The MiniHarness security layer integrates all these defenses:

- PermissionDecisionEngine: Permission decisions
- PathValidator: Path validation (5 layers)
- DangerousCommandDetector: Dangerous command detection
- SecureToolExecutor: Unified execution

This code provides an instructional foundation for a production security layer. Before deployment, add the fine-grained permissions described in Section 12.2, sandboxing, and audit configuration.

### Common Pitfalls

#### Pitfall 1: Assuming a Blocklist Is Enough

**Mistake**: Relying on a blocklist to stop dangerous commands such as rm and dd.
**Problems**:

- New commands appear continually.
- Commands have many variants, such as /usr/bin/rm, rm, and ./rm.
- Pipeline combinations are difficult to enumerate exhaustively.

**Recommended approach**: Combine a blocklist with runtime isolation (a sandbox).

#### Pitfall 2: Using Regex to Detect Path Traversal

**Mistake**: Using a regular expression to check for “../”.
**Problems**:

- URL encoding: ..%2f
- Unicode: ..%u002f
- Multiple layers of encoding can bypass the check.

**Recommended approach**: Normalize the path first (decoding and Unicode normalization), then check boundaries.

#### Pitfall 3: Applying One Permission Policy to Every Tool

**Mistake**: Requiring user approval for every tool or automatically allowing every tool.
**Problems**:

- Excessive approval requests cause user fatigue.
- Excessive restrictions reduce usability.

**Recommended approach**: Adapt decisions to each tool's risk level and the user's history.

#### Pitfall 4: Omitting the Sandbox

**Mistake**: Relying solely on guardrails to block dangerous commands.
**Problems**:

- New dangerous patterns continue to emerge.
- Guardrails can contain bugs.

**Recommended approach**: Use both guardrails and a sandbox.

### Relationship to AI Safety Research

Harness security focuses on engineering controls. AI safety research focuses on model alignment:

| Dimension | AI Safety Research | Harness Security Engineering |
|-----|----------|----------------|
| Focus | Alignment of LLM outputs | Isolation of tool execution |
| Defense | Countering prompt injection | Detecting path traversal |
| Assumption | An LLM can be deceived | Tool execution must be constrained |
| Methods | Alignment training, red teaming | Permission frameworks, sandboxes |
| Metrics | Alignment scores | Defense coverage |

The two approaches complement each other. A secure harness system needs both layers of protection.

### Production Readiness Checklist

Before deployment, verify the following:

- [ ] All tool calls pass through the permission decision engine.
- [ ] All file paths pass through the five-layer PathValidator.
- [ ] All bash commands pass through DangerousCommandDetector.
- [ ] Tools run in a sandbox with at least container-level isolation.
- [ ] Audit logs capture all permission decisions and reasons for denial.
- [ ] Permission policies are documented and reviewed regularly.
- [ ] Path allowlists are explicitly defined.
- [ ] Timeouts balance denial-of-service (DoS) prevention with usability.
- [ ] Logs redact privacy-sensitive information.
- [ ] Security audits and red team tests run regularly.

### Emerging Developments

#### 1. Large Language Models in Permission Decisions

Claude Code's Auto Mode routes tool calls to a permission classifier that assesses risk based on the current repository, trusted infrastructure, and deny/allow rules. Do not assume that the underlying implementation uses a fixed-size local model or a publicly documented two-stage LLM process. Classifier-based permission decisions represent an important development in permission frameworks.

#### 2. Symbolic Execution for Path Validation

Highly sensitive applications in fields such as finance and healthcare can use symbolic execution to statically analyze tool calls for path traversal before execution. The performance overhead is substantial.

#### 3. Permission Request Propagation in Multi-Agent Systems

When a subagent needs higher privileges, its request propagates up to the parent agent or the user. This enables fine-grained permission delegation.

#### 4. Trusted Execution Environments

Technologies such as AMD SEV, ARM TrustZone, and the newer Intel TDX and Arm CCA can isolate tool execution to prevent container escapes. Note that Intel has removed SGX from its latest CPU product lines. AMD SEV (full VM memory encryption) and Intel TDX (VM-level protection) are becoming mainstream choices for trusted execution environments (TEEs) in the cloud.

#### 5. Next-Generation Lightweight Sandboxes

Several new sandbox options for AI agents emerged alongside Firecracker in 2025–2026. Examples include Microsoft LiteBox (a Rust-based library OS), Fly.io Sprites (persistent lightweight VMs that take just 1–2 seconds to create), and Daytona (sandbox creation in under 90 ms). These options offer more ways to balance isolation strength and startup performance.

### Further Reading

- OWASP Top 10 for Agentic Applications 2026: https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/
- OWASP Top 10 for LLM Applications 2025: https://genai.owasp.org/resource/owasp-top-10-for-llm-applications-2025/
- OWASP Path Traversal: https://owasp.org/www-community/attacks/Path_Traversal
- Linux Capabilities: https://man7.org/linux/man-pages/man7/capabilities.7.html
- AppArmor Security Profiles: https://gitlab.com/apparmor/apparmor/-/wikis/home
- Container Security Best Practices: https://kubernetes.io/docs/concepts/security/
- NIST AI Risk Management Framework: https://www.nist.gov/itl/ai-risk-management-framework

---

Chapter 12 addressed two questions about harness systems: “What must an agent never do?” (permissions and guardrails) and “What can it do once execution begins?” (sandbox isolation). The next chapter turns to “How do we verify that it did the right thing?” through evaluation and quality assurance.
