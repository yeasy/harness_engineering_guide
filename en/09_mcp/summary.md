## Chapter Summary

### Review of Key Concepts

#### 9.1 Designing MCP Integration for a Harness

[Chapter 4 of the *Claude Technical Guide*](https://baohua.ai/books/claude_guide/en/04_mcp/index.html) covers MCP fundamentals. This section reviews the concepts needed for integration.

**Core MCP concepts**:

- Host/Client/Server model: The agent or LLM runs inside the host. The MCP client is a protocol component that the host manages. Each client establishes an isolated connection to a single server.
- JSON-RPC 2.0: All messages use standard JSON-RPC.
- Three primitives: Tools, Resources, and Prompts.
- Stateless operation: The protocol has no `initialize` handshake. Each request includes `io.modelcontextprotocol/protocolVersion` and `io.modelcontextprotocol/clientCapabilities` in `params._meta`. The server must not infer state from previous requests on the same connection. To carry state across requests, the client must explicitly pass an identifier with each request.
- Single-call discovery: One call to `server/discover` returns `supportedVersions`, `capabilities`, `ttlMs`, `cacheScope`, and optional `instructions`. Servers must implement this method. Clients may choose whether to call it.

**Why MCP became an industry standard**:

1. It addresses fragmented tool integration, where each tool requires a separate integration.
2. It reduces costs. Tool developers write one integration that works with every framework.
3. It supports distributed systems. Servers can run on localhost or remotely.
4. Servers can request input from clients. As of 2026-07-28, servers use MRTR to return an `input_required` result. Server-initiated sampling is deprecated.

**The three primitives in detail**:

| Primitive | Purpose | Examples |
|------|------|------|
| Tools | Callable functions or services | fetch_weather, send_email, query_db |
| Resources | Data that clients can read | Files, database records, web pages |
| Prompts | Prompt templates | code_review_template, translation_template |

**Design philosophy**:

- Minimalism: Just three primitives cover 99% of use cases.
- Schema-driven design: All definitions use JSON Schema.
- Scope of standardization: stdio and Streamable HTTP are standardized transports. HTTP authorization follows the MCP authorization specification. The host process or environment supplies stdio credentials.
- Streaming: Large payloads can be transferred in chunks.

#### 9.2 Transport Layer: stdio and Streamable HTTP

**Comparison of standard transports**:

| Feature | stdio | Streamable HTTP |
|------|-------|-----------------|
| Architecture | Local process | POST to a single endpoint, with either a JSON response or a request-scoped SSE stream |
| Latency | <1ms | <100ms |
| Deployment | Local | Network |
| Scalability | One client, one server | One server, multiple clients |
| Complexity | Minimal | Moderate |

**Choosing a transport**:

- Local development or a single machine → **stdio**
- Network deployment or multiple clients → **Streamable HTTP** (a standard MCP transport)

**Connection management**:

- stdio: Use a process pool to avoid repeatedly starting processes.
- HTTP: Use aiohttp’s connection pool and connection limits.
- Request headers: Every POST must include `MCP-Protocol-Version` and `Mcp-Method`. The version must match the one in `_meta`, or the server returns `-32020` with HTTP 400. `tools/call`, `resources/read`, and `prompts/get` also require `Mcp-Name`. `Accept` must list both `application/json` and `text/event-stream`.
- No sessions or stream resumption: The protocol no longer supports persistent GET streams, `Mcp-Session-Id`, session termination via DELETE, or stream resumption with `Last-Event-ID`. Closing the SSE response stream signals cancellation.
- Long-lived notifications: The client sends a POST with `subscriptions/listen` to open a long-lived SSE stream. The stream carries only the notification types the client subscribed to. Each notification includes `io.modelcontextprotocol/subscriptionId` in `_meta`. Request-scoped notifications such as progress and message notifications do not use this stream.
- HTTP authorization: Follow the MCP authorization specification and use mechanisms such as OAuth 2.1, protected resource metadata, and PKCE. The stdio transport obtains credentials from the host environment.

**Key code**:

```python
# stdio client
client = StdioMCPClient("/path/to/server")
client.start()
client.discover()
response = client.send_request("tools/list")

# Streamable HTTP client
client = StreamableHttpMCPClient("http://localhost:8000")
await client.connect()
response = await client.send_request("tools/list")
```

#### 9.3 Developing an MCP Server

**Development steps**:

1. Define tools.
2. Define resources.
3. Define prompts.
4. Implement handlers.
5. Choose a transport and start the server.

**Core code structure**:

```text
class MCPServerBase:
    def register_tool(name, description, input_schema, handler)
    def register_resource(uri, name, description, mime_type, reader)
    def register_prompt(name, description, arguments, generator)
    async def handle_request(request)
```

**Best practices for defining tools**:

- inputSchema must be a complete JSON Schema.
- description should be clear and easy for an LLM to understand.
- Support optional parameters for flexibility.

**Best practices for defining resources**:

- Use structured URIs such as `scheme://path/to/resource`.
- Support list and read operations.
- Support streaming for large files.

**Error handling**:

- Return all errors in JSON-RPC 2.0 error format.
- Provide meaningful error messages.
- Log errors on the server.
- Missing required `_meta` fields: Return `-32602` (with HTTP 400 over Streamable HTTP).
- Required capability missing from the client’s declaration: Return `MissingRequiredClientCapabilityError` (`-32021`, HTTP 400) and list the required capabilities in `data.requiredCapabilities`.
- Unknown method: Return `-32601` (HTTP 404). Unsupported protocol version: Return `UnsupportedProtocolVersionError` (`-32022`, HTTP 400) and list the versions the server supports.
- Resource not found: Return `-32602`. Clients should still accept `-32002` from older servers.

#### 9.4 MCP Integration Patterns for a Harness

**Five system-level integration concerns**:

1. **Dynamic discovery**: MCPToolRegistry

   - Automatically discover tools on all servers.
   - Build a tool → servers mapping.
   - Support periodic rediscovery.

2. **Schema caching**: Multilevel cache

   - L1: In-memory cache (frequently used tools)
   - L2: Disk cache (all tools)
   - L3: Remote cache (Redis)
   - Caching can reduce token consumption from repeated tool descriptions.

3. **Permission isolation**: PermissionGateway

   - Register permissions for each agent.
   - Check permissions for tool calls.
   - Require human approval for high-risk operations.

4. **Audit trail**: Complete call logs

   - Log every tool call.
   - Include the agent ID, arguments, and result.
   - Support log exports for compliance.

5. **Graceful degradation**: FallbackHandler

   - Use alternatives when a server fails.
   - Support phased rollouts and A/B testing.
   - Support canary deployments.

**Key code**:

```python
# Register a server
registry = MCPToolRegistry()
await registry.register_server(MCPServerConfig(...))

# Discover tools
tools_by_server = await registry.discover_tools()

# Call a tool
success, result = await registry.call_tool(
    tool_name, arguments, agent_id
)
```

#### 9.5 Implementing MCP Integration in MiniHarness

**Architecture**:

```mermaid
flowchart LR
    A["Agent"] --> B["MCPToolAdapter"]
    B --> C["MCPToolRegistry"]
    C --> D["MCP Servers"]
    B --> E["ToolSchemaCache"]

    style A fill:#e3f2fd
    style B fill:#fff3e0
    style C fill:#f3e5f5
    style D fill:#e8f5e9
    style E fill:#fff9c4
```

**Core components**:

1. **ToolSchemaCache**: Manages the schema cache

   - Supports in-memory and disk storage.
   - Automatically expires entries based on TTL.
   - Tracks the cache hit rate.

2. **MCPToolRegistry**: Registers and discovers tools

   - Maintains server configurations and clients.
   - Maps tools → servers.
   - Routes tool calls.

3. **MCPToolAdapter**: Adapts tools for LLMs

   - Converts MCP tools to the format the LLM expects.
   - Parses input.
   - Handles errors.

4. **MiniHarnessWithMCP**: Provides the integration entry point

   - Initializes all components.
   - Provides a unified API.
   - Collects statistics and supports monitoring.

**Key methods**:

```python
harness = MiniHarnessWithMCP()
await harness.initialize()

# Get tools
tools = await harness.get_tools_for_agent()

# Call a tool
result = await harness.process_tool_call(
    tool_name, tool_input, agent_id
)
```

### How This Chapter Fits into the Harness

#### Architectural Role

MCP fits into the harness architecture as follows:

```yaml
L1: Protocol (MCP specification)
  ↓
L2: Transport (stdio / Streamable HTTP)
  ↓
L3: Server (tool/resource/prompt implementations)
  ↓
L4: Integration (Registry / Cache / Permission)
  ↓
L5: Application (MiniHarness / Agent)
```

#### Connections to Other Chapters

- **← Chapter 8**: Task orchestration provides the execution framework for MCP tools.
- **Chapter 9**: MCP provides the tool ecosystem.
- **→ Chapter 10**: Schema caching, permissions, and related features are production requirements.
- **→ Chapter 11**: Fault tolerance and graceful degradation when MCP fails.

### Key Metrics

#### Performance Metrics

These design targets are illustrative. Actual performance depends on the number of tools, schema sizes, and cache hit rate (see Sections 9.4 and 9.5).

| Metric | Illustrative Value | Notes |
|------|-----|------|
| Schema cache hit rate | 95%+ | Fast discovery of frequently used tools |
| Tool discovery latency (cached) | <5ms | vs. 200–500ms without caching |
| Number of tool discovery requests | Depends on workload | Schema cache hits eliminate repeated queries |
| Connection reuse rate | 90%+ | Fewer TCP handshakes |

#### Reliability Metrics

| Metric | Target | Description |
|------|------|------|
| Tool call success rate | 99.9% | Success on the first attempt |
| Fallback success rate | 98%+ | When a server fails |
| Audit log coverage | 100% | Every call is logged |
| Permission check coverage | 100% | Unauthorized calls are blocked |

### Frequently Asked Questions and Best Practices

#### Q1: How long should schemas stay in the cache?

**Answer**: The 2026-07-28 revision of MCP requires servers to return `ttlMs` and `cacheScope` in results from methods such as `tools/list`. Clients should give these values precedence. They must not share results with a `cacheScope` of `"private"` across users. For servers running version 2025-11-25 or earlier, which omit both fields, start with 3600 seconds (1 hour) and adjust based on how often tools change. For frequently updated tools, shorten the TTL to 600 seconds. For tools that rarely change, extend it to 86400 seconds (1 day).

#### Q2: How should I handle MCP server authentication?

**Answer**:

1. **API key**: Pass `Authorization: Bearer <key>` in an HTTP header.
2. **OAuth**: HTTP servers should expose Protected Resource Metadata as specified by the MCP authorization specification. Clients discover the authorization server through the `WWW-Authenticate` challenge and include `resource` in token requests. OAuth 2.0 Dynamic Client Registration (DCR) is deprecated. New implementations should prefer Client ID Metadata Documents.
3. **mTLS**: Configure certificates in the HTTP client.
4. **Custom**: Servers can define any authentication method.

#### Q3: How can I improve the schema cache hit rate?

**Answer**:

1. Preload schemas for frequently used tools at application startup.
2. Adjust TTLs based on access frequency.
3. Use a multilevel cache (memory → disk → remote).
4. Regularly review cache statistics and tune the cache.

#### Q4: How do I integrate permissions with an SSO system?

**Answer**:

```python
# Get the agent's permissions from SSO
async def load_permissions_from_sso(agent_id: str):
    sso_response = await sso_client.get_user_permissions(agent_id)
    gateway.register_permission(agent_id, sso_response['tools'])
```

#### Q5: How do I maintain compatibility during server upgrades?

**Answer**:

1. The client first sends a request using the current protocol version. Over HTTP, if it receives a 400 response, it inspects the response body. A recognizable JSON-RPC error from the newer protocol indicates that the server supports that protocol. Correct the request based on the error and retry. If the body is empty or unrecognizable, fall back to the `initialize` handshake.
2. Over stdio, probe the server with `server/discover`. A successful response indicates support for the newer protocol. Otherwise, fall back to the handshake.
3. For compatibility with older servers, treat a missing `resultType` as `"complete"` and continue to accept `-32002` for missing resources.
4. When a server that supports only the newer protocol receives legacy traffic, it should return `405 Method Not Allowed` for GET and DELETE requests to the endpoint and ignore `Mcp-Session-Id` and `Last-Event-ID`.
5. Roots, Sampling, and Logging are deprecated but will remain available for at least 12 months. The earliest possible removal date for the HTTP+SSE transport is three months after SEP-2596 is finalized, so prioritize migrating away from it. Both old and new paths must remain functional throughout the deprecation period.
6. Cache schema hashes to detect changes, rediscover tools when versions change, and support running multiple server versions in parallel.

### Code Snippet Quick Reference

#### Build a Request with Metadata

```python
META = {
    "io.modelcontextprotocol/protocolVersion": "2026-07-28",
    "io.modelcontextprotocol/clientCapabilities": {},
    "io.modelcontextprotocol/clientInfo": {"name": "mini-harness", "version": "1.0"},
}

request = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/call",
    "params": {"name": "my_tool", "arguments": {"param": "value"}, "_meta": META},
}
```

#### Handle input_required (MRTR)

```python
result = await send(request)
if result.get("resultType") == "input_required":
    params = dict(request["params"])
    params["inputResponses"] = {
        key: await resolve(req)
        for key, req in result.get("inputRequests", {}).items()
    }
    if "requestState" in result:
        # requestState is opaque to the client. Return it unchanged, without parsing or modifying it.
        params["requestState"] = result["requestState"]
    # The retry must use a different JSON-RPC id
    result = await send({**request, "id": 2, "params": params})
```

#### Add an MCP Server

```python
await registry.add_server(MCPServerConfig(
    server_id="my_server",
    server_name="My Tool Server",
    transport_type="streamable_http",
    endpoint="http://localhost:8000",
))
```

#### Discover and Retrieve Tools

```python
await registry.discover_tools()
schema = await registry.get_tool_schema("my_tool")
tools = await adapter.get_available_tools()
```

#### Call a Tool

```python
success, result, error = await registry.call_tool(
    "my_tool", {"param": "value"}, agent_id="agent1"
)
```

#### Check Cache Statistics

```python
stats = harness.get_stats()
print(f"Cache hit rate: {stats['schema_cache']}")
```

### Future Extensions

#### Short-Term Improvements

1. Implement tool priorities and rate limits.
2. Add tool usage statistics.
3. Support tool groups and namespaces.
4. Implement tool versioning.

#### Long-Term Plans

1. Distributed schema caching (Redis)
2. Tool sharing among agents
3. A tool marketplace and recommendation system
4. Automatic tool optimization based on usage patterns
5. MCP SDKs for multiple programming languages

### Chapter Recap

The MiniHarness implementation illustrates how transport, server design, discovery, and access controls work together.

**Key takeaways**:

- A common interface across vendors helped establish MCP as an industry standard.
- Servers expose three primitives, Tools, Resources, and Prompts.
- In the stateless protocol, each request carries the version and client capabilities in `_meta`. One `server/discover` call retrieves server information. Under MRTR, the client responds to `input_required` by supplying the missing input and retrying with a new request ID.
- Choose a transport for the deployment and retain the `initialize` handshake where legacy servers require it.
- An MCP server defines tools and resources and implements the chosen transport.
- A registry lets a harness discover and manage multiple servers.
- Caching schemas reduces discovery requests.
- Permission checks restrict access. Audit logs record tool use.

A common protocol simplifies integration across vendors. Chapter 10 examines performance optimization, and Chapter 11 addresses reliability.
