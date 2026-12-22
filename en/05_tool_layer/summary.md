## Chapter Summary

**The tool layer connects external capabilities through one interface and checks permissions, parameters, time limits, and results around every call.**

- **Tool abstraction (5.1)**: Every tool takes a dictionary and returns a `ToolResult`. Type conversion stays inside `TypedTool`. The registry caches schemas and rejects duplicate names.
- **Execution pipeline (5.2)**: The pipeline finds the tool, checks permissions, validates input, executes, processes the result, and records it. If a permission check raises an error, the call is not allowed. Failed calls are recorded too. Read-only tools can run concurrently, and all others run one at a time.
- **Types and extensions (5.3)**: Tools fall into four categories: execution, network, agent, and specialized. Decorators, composite tools, and conditional tools must keep the permission checks of the tools they contain. Only read-only or idempotent tools should be retried automatically.
- **Dynamic loading (5.4)**: Deferred loading reduces the context used by tool definitions. OpenClaw resolves duplicate skill names through seven levels of precedence. MCP tools are denied by default, and their names include the server ID.
- **MiniHarness implementation (5.5)**: A four-stage pipeline demonstrates lookup, authorization, execution, and result handling. Add input validation, timeouts, and a permission context before using it in production. The runnable code is in `lab/mini_harness/tools/`.

| Decision | What to Consider |
|------|---------|
| Concurrent or sequential execution | Whether the tool is read-only; tools that modify state run alone |
| Automatic retries | Whether repeating the call causes further side effects; a timeout does not mean nothing happened |
| Upfront or deferred loading | The context used by tool definitions and how accurately the model selects tools |
| Caching results | Whether entries can be invalidated promptly after a write |

The next chapter covers the memory and context subsystem.
