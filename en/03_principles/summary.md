## Chapter Summary

The five principles address different parts of the same design problem.

### How the Five Design Principles Fit Together

Constraints, verifiability, progressive trust, and failure handling make a harness safer, more reliable, and easier to manage. Agent ergonomics makes it easier for autonomous agents to use.

```mermaid
graph TD
    A["Constraints First"] -->|Define system boundaries| B["Verifiability"]
    B -->|Ensure system observability| C["Progressive Trust"]
    C -->|Gradually expand system permissions| D["Assume Failure"]
    D -->|Prepare for inevitable failures| E["Production-Grade Harness"]
    F["Agent Ergonomics"] -->|Make the harness easy for agents to use| E

    style A fill:#ffebee
    style B fill:#fff9c4
    style C fill:#e8f5e9
    style D fill:#e3f2fd
    style F fill:#ede7f6
    style E fill:#f3e5f5
```

### The Role of Each Principle

#### 1. Constraints First

**Core idea**: First define what the agent cannot do. Then grant capabilities within those boundaries.

**Key elements**:

- Permissions: Which resources can the agent access?
- Operations: Which operations are prohibited?
- Time: When are operations allowed?
- Data: What kinds of data can the agent process?

**Implementation options**:

- Allowlists (most secure and restrictive)
- Denylists (moderately secure and more flexible)
- Rules engines (configurable security and the most flexibility)

Claude Code puts constraints first through protected files and dangerous patterns. OpenClaw defines boundaries in its SOUL.md constraints document.

#### 2. Verifiability

**Core idea**: Every operation in the system is observable, traceable, and replayable.

**Three levels**:

1. **Operation logs**: Record what happened.
2. **Execution traces**: Record causal relationships between operations.
3. **Replayability**: Reproduce an execution given the same inputs.

**Key techniques**:

- Structured logging for easy search and analysis
- Distributed tracing to show the full execution path
- Execution replay to verify system consistency

Claude Code uses OpenTelemetry configuration to export metrics and log events. It also offers a traces beta that is disabled by default. OpenClaw uses Lobster’s deterministic logs to replay executions.

#### 3. Progressive Trust

**Core idea**: Gradually expand permissions as you observe and learn from the agent’s behavior. Avoid granting full trust at the outset.

**Trust levels** (lowest to highest):

1. Manual Only: A human performs all operations.
2. Approve Always: Every step requires approval.
3. Approve Once: A single approval at the start covers the task.
4. Ask First: The agent asks before performing critical operations.
5. Auto with Notification: The agent acts automatically and sends a notification.
6. Full Trust: The agent is fully trusted (rare).

**Raising and lowering trust levels**:

- Raising a trust level requires clear evidence and criteria.
- Lowering a trust level allows a quick response to problems.
- Monitoring and evaluation are continuous.

#### 4. Assume Failure

**Core idea**: Assume that every step can fail and design failure handling in advance.

**Failure types and responses**:

- Transient failure → Retry
- Permanent failure → Graceful degradation or fallback
- Partial failure → Isolation (bulkhead pattern)
- Cascading failure → Circuit breaker

**Key mechanisms**:

- Retries with exponential backoff to avoid the thundering herd effect
- Checkpoints and transactions to support recovery partway through execution
- Continuous monitoring and alerting to detect failures quickly

#### 5. Agent Ergonomics

**Core idea**: Design software systems and development tools for agents rather than humans. Make the harness and its tools easy for autonomous agents to use through clear instructions, fast feedback, and standardized interfaces.

**Three guiding principles**:

1. **Minimize friction**: Provide consistent, structured interfaces with low overhead to reduce context switching as agents move between systems.
2. **Maximize information density**: Remove redundancy and formatting overhead. Choose the most information-dense representation, such as Markdown instead of HTML.
3. **Trust the model’s capabilities**: Replace constraints based on human work habits with constraints based on risk and compliance requirements.

**Key techniques**:

- Unified, structured storage for data, state, and memory in place of multiple disconnected interfaces
- Consistent tool invocation conventions and return formats
- Fast, consistent feedback loops that avoid unnecessary waits for asynchronous operations

Dongxu Huang proposed this principle at QCon 2026. It reminds designers that autonomous agents have taken over from humans as the users of the harness.

### How the Five Principles Interact

The five principles reinforce one another. The first four—constraints first, verifiability, progressive trust, and assume failure—keep the system secure and reliable. Agent ergonomics shapes how all four are implemented, making constraints, logs, trust assessments, and fault tolerance mechanisms easy for agents to use.

```mermaid
graph TB
    A["Constraints First"]
    B["Define boundaries"]
    C["Constraints"]
    D["Verifiability"]
    E["Auditing"]
    F["Monitor behavior"]
    G["Progressive Trust"]
    H["Expand permissions"]
    I["Sufficient evidence"]
    J["Assume Failure"]
    K["Design failure handling"]
    L["Rapid recovery"]
    M["Source of evidence"]
    N["Agent Ergonomics"]
    O["Agent-friendly presentation"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    C --> G
    G --> H
    H -.-> I
    J --> M
    M --> L
    D --> J
    K --> L
    N --> O
    O -.->|Low-friction constraints| A
    O -.->|Information-dense logs| D
    O -.->|Structured evidence| G

    style A fill:#ffebee
    style C fill:#fff3e0
    style D fill:#fff9c4
    style G fill:#f0f4c3
    style E fill:#e8f5e9
    style H fill:#e0f2f1
    style N fill:#ede7f6
```

### Applying the Principles Together

In practice, system designers need to apply all five principles together.

**Designing a Funds Transfer System**

**Constraints First**: Define the agent’s permissions.

```python
permissions = {
    "transfer_money": {
        "max_amount_per_operation": 1000,
        "max_amount_per_day": 10000,
        "requires_approval": "Approve Always"
    }
}
```

**Verifiability**: Log every transfer.

```text
Trace ID: trace-2024-04-01-001
Step 1: Check balance
Step 2: Validate transfer
Step 3: Execute transfer
Step 4: Send confirmation
→ A complete operation log for subsequent audits
```

**Progressive Trust**: Gradually expand permissions based on the agent’s performance.

```text
Initially: Approve Always (every transfer requires human approval)
After 30 days: Approve Once (one approval at the start of the task)
After 90 days: Ask First (small transfers are automatic, large transfers require confirmation)
After 180 days: Auto with Notification (execute automatically and notify the user)
```

**Assume Failure**: Plan how to handle potential failures.

```text
Failure scenario 1: Network timeout → Retry 3 times with the same idempotency key
Failure scenario 2: Insufficient funds → Notify the user
Failure scenario 3: External API outage → Use cached exchange rates
Failure scenario 4: Multiple failed transfers → Trip the circuit breaker and stop new transfers
```

**Agent Ergonomics**: Implement these constraints in a form that agents can use easily.

```text
Risk-based constraints instead of habitual practices: Allow small transfers automatically. Require approval only for suspicious transactions or those over the limit.
Consistent interfaces: Transfers, queries, and audits all return Result objects with the same structure.
High information density: Use structured fields instead of HTML pages for receipts to reduce token usage and parsing costs.
```

### How This Chapter Builds on the First Two

The first three chapters follow this progression:

```mermaid
graph TD
    A["<b>Chapter 1: Introduction</b><br/>Why do we need a harness?"] --> B["<b>Chapter 2: Architecture Overview</b><br/>Harness system design"]
    B --> C["<b>Chapter 3: Design Principles ← You are here</b><br/>How to design a harness correctly"]

    style A fill:#e8f5e9
    style B fill:#fff9c4
    style C fill:#ffebee,stroke:#c62828,stroke-width:2px
```

### Applying These Principles in MiniHarness

The MiniHarness project applies these principles in the following ways.

#### Constraints First in MiniHarness

Implement the constraints-first principle in the tool registry:

```python
# Add permission checks to the ToolRegistry from Chapter 2

from mini_harness.security.permissions import Decision, PermissionDecisionEngine

class ToolRegistry:
    def __init__(self, permissions: PermissionDecisionEngine):
        self.permissions = permissions

    async def call_tool(self, tool_name, params, user_id):
        # Neither ASK_USER nor DENY runs the tool, but ASK_USER may be retried after approval
        decision = self.permissions.decide(tool_name, user_id)
        if decision != Decision.ALLOW:
            raise PermissionError(f"{tool_name}: {decision.name}")

        return await self._execute_tool(tool_name, params)
```

#### Verifiability in MiniHarness

Use structured logging to make execution verifiable:

```python
# Add execution logs

from mini_harness.reliability.logging import StructuredLogger

class ToolExecutor:
    def __init__(self, logger: StructuredLogger):
        self.logger = logger

    async def execute(self, tool_name, params):
        self.logger.info("Tool execution started", tool_name=tool_name)

        result = await self._execute_tool(tool_name, params)

        self.logger.log_tool_call(
            tool_name,
            duration_ms=result.execution_time * 1000,
            status="success" if result.success else "error",
            error=result.error_type
        )
        return result
```

#### Progressive Trust in MiniHarness

Manage permission levels to support progressive trust:

```python
# Add permission level management

from mini_harness.security.permissions import PermissionLevel

class AgentTrustManager:
    async def update_trust_level(self, agent_id):
        current_level = await self.get_agent_level(agent_id)

        # Automate only ASK → AUTO. DENY is an explicit prohibition that no success rate can lift
        if current_level != PermissionLevel.ASK:
            return

        # Simplified promotion criteria; see 3.3.4 for the full version
        history = await self.get_agent_history(agent_id)
        if history.total_operations >= 1000 and history.success_rate >= 0.995:
            await self.promote_agent(agent_id, PermissionLevel.AUTO)
```

#### Assuming Failure in MiniHarness

Implement fault tolerance mechanisms to handle failures:

```python
# Add retries and graceful degradation

import asyncio
import json
from mini_harness.reliability.resilience import RetryConfig

class ResilientToolExecutor:
    # PermissionError is a subclass of OSError, so list the retryable exceptions explicitly
    RETRY = RetryConfig(
        max_attempts=3, retryable_exceptions={ConnectionError, TimeoutError}
    )

    def __init__(self, tool_registry, read_only_tools):
        self.tool_registry = tool_registry
        self.read_only_tools = read_only_tools
        self.cached_results = {}

    async def execute(self, tool_name, params, user_id):
        # A write may already have taken effect, so never retry it automatically or pass off an old result as success
        if tool_name not in self.read_only_tools:
            return await self.tool_registry.call_tool(tool_name, params, user_id)

        cache_key = (user_id, tool_name, json.dumps(params, sort_keys=True))
        for attempt in range(1, self.RETRY.max_attempts + 1):
            try:
                result = await self.tool_registry.call_tool(tool_name, params, user_id)
            except Exception as e:
                if not self.RETRY.should_retry(e):
                    raise
                if attempt == self.RETRY.max_attempts:
                    if cache_key in self.cached_results:
                        return self.cached_results[cache_key]
                    raise
                await asyncio.sleep(self.RETRY.calculate_delay(attempt))
            else:
                self.cached_results[cache_key] = result
                return result
```

### Evaluation Checklists

Use the following checklists to verify that your harness implements the five principles correctly.

#### Constraints First Checklist

- [ ] The resources the agent can access are clearly defined.
- [ ] Prohibited operations are listed.
- [ ] Permission checks are in place.
- [ ] Time and data constraints are defined.

#### Verifiability Checklist

- [ ] The audit log records every operation.
- [ ] Execution traces show the full execution path.
- [ ] Critical operations can be replayed.
- [ ] The system provides human-readable summaries and detailed machine-readable logs.

#### Progressive Trust Checklist

- [ ] Trust levels and promotion criteria are defined.
- [ ] The system evaluates whether to expand permissions.
- [ ] Triggers for reducing permissions are in place.
- [ ] Changes in trust levels over time can be visualized.

#### Assume Failure Checklist

- [ ] Potential failure types have been identified.
- [ ] A response has been designed for each failure type.
- [ ] Retries, fallbacks, isolation, circuit breakers, and other fault tolerance mechanisms are in place.
- [ ] Monitoring and alerting systems detect failures quickly.

#### Agent Ergonomics Checklist

- [ ] Tools and interfaces follow consistent invocation conventions and return formats to reduce context switching for agents.
- [ ] State, memory, and logs share a structured store wherever possible instead of being scattered across separate systems.
- [ ] Information sent to agents is dense and free of visual embellishments and redundancy (for example, Markdown/JSON is preferred over HTML/XML).
- [ ] Constraints reflect actual risks and compliance requirements instead of simply reproducing human workflow habits.
- [ ] Agents receive fast, consistent feedback after performing operations.

### Common Pitfalls

#### Pitfall 1: Excessive Constraints

**Problem**: The agent receives almost no permissions for security reasons.
**Result**: The agent cannot do meaningful work.
**Solution**: Use progressive trust to expand permissions gradually.

#### Pitfall 2: Neglecting Verifiability

**Problem**: The system omits detailed logs to improve performance.
**Result**: Problems cannot be diagnosed when they arise.
**Solution**: Log enough information for debugging and use asynchronous logging to avoid a performance penalty.

#### Pitfall 3: Assuming Nothing Will Fail

**Problem**: Designers assume the system is reliable enough to need no additional failure handling.
**Result**: A minor failure causes a major incident.
**Solution**: Design failure handling in advance.

#### Pitfall 4: Leaving Permissions Unchanged

**Problem**: Permissions are never adjusted after they are defined.
**Result**: Permissions become either too broad, compromising security, or too restrictive, reducing efficiency.
**Solution**: Regularly review and adjust permissions based on operational data.

### Alignment with Industry Best Practices

The five principles correspond to industry best practices in systems engineering:

- **Constraints First** ↔ “Prefer allowlists to denylists” (security engineering)
- **Verifiability** ↔ “Logging and tracing” (site reliability engineering best practices)
- **Progressive Trust** ↔ “Gradual rollout” (DevOps practice)
- **Assume Failure** ↔ “Chaos engineering” (system reliability)
- **Agent Ergonomics** ↔ “Developer experience/API-first design” (adapted for agents)

### Summary and Next Steps

This chapter established five design principles for harness systems. These principles are:

1. **Complementary**: Together, they form a complete, secure, reliable, and manageable system.
2. **Actionable**: Each translates into concrete engineering practices that go beyond abstract philosophy.
3. **Measurable**: Each can be evaluated using specific metrics.

Chapter 4 begins the implementation of individual subsystems. All five principles apply throughout.

### Key Concepts at a Glance

| Principle | Core Idea | Key Techniques | Evaluation Criteria |
|------|---------|---------|---------|
| Constraint-first design | Set limits before granting capabilities | Permission checks, isolation | The agent’s permitted actions are clear. |
| Verifiability | Every step is auditable | Logging, tracing, replay | You can reproduce the details of any operation. |
| Progressive Trust | Trust develops gradually | Permission assessments, promotion and demotion | Promotion criteria are clear. |
| Design for failure | Any step can fail | Retries, fallbacks, isolation | A single failure cannot bring down the system. |
| Agent ergonomics | Design interfaces for agent users | Consistent interfaces, concise information, risk-based constraints | Agents can use the system with minimal friction. |

The next chapter covers the implementation of the runtime engine.
