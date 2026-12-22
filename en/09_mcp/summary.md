## Chapter Summary

MCP gives the harness a standard protocol for connecting to external tools. [Chapter 4 of the *Claude Technical Guide*](https://baohua.ai/books/claude_guide/en/04_mcp/index.html) covers the fundamentals. This chapter covers transports, server development, and system-level integration.

- **Integration design (9.1)**: The host manages MCP clients, and each client connects to one server. The protocol has no handshake. Every request carries the protocol version and client capabilities in `params._meta`, and servers must not infer state from earlier requests. Claim an execution ID before a call with side effects, and do not retry automatically when the outcome is unknown.
- **Transport layer (9.2)**: Use stdio on a single machine and Streamable HTTP across a network. HTTP requests use POST only, and protocol headers must match `_meta`. HTTP authorization uses the authorization code flow with PKCE and validates `state` and `iss`.
- **Server development (9.3)**: Servers define tools with JSON Schema and implement handlers for resources and prompts. Return protocol errors as JSON-RPC error codes. Put a tool's own failure in the result and mark it with `isError`.
- **System-level integration (9.4)**: The registry handles discovery and routing. The schema cache follows `ttlMs` and `cacheScope`, and never reuses private results across authorization contexts. The permission gateway rejects unauthorized calls and waits for a decision on high-risk operations. A denial must not trigger a fallback.
- **MiniHarness implementation (9.5)**: Every tool call passes through one secure execution entry point. The runnable code is in `lab/mini_harness/mcp/`.

Handle common errors as follows:

| Condition | Error code | HTTP status | Response |
|------|--------|-----------|------|
| Missing required `_meta` field | `-32602` | 400 | Correct the request |
| Tool, resource, or prompt not found | `-32602` | 400 | Run discovery again. Accept `-32002` from older servers. |
| Protocol header does not match `_meta` | `-32020` | 400 | Correct the request |
| Client did not declare a required capability | `-32021` | 400 | Declare it or use another server |
| Unsupported protocol version | `-32022` | 400 | Choose one of the returned versions |
| Unknown method | `-32601` | 404 | Stop calling the method |

The schema cache only reduces round trips between the client and the server. Each independent request to the model must still include the tool definitions it needs, so the cache does not reduce tokens by itself.

The next chapter covers configuration, caching, and cost management for these components in production.
