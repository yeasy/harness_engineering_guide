# Chapter 9: MCP and Tool Ecosystem Integration

Anthropic introduced the Model Context Protocol (MCP) in November 2024. This open protocol defines how agent applications connect to external tools, data, and prompt templates. OpenAI, Google, and others have since adopted it.

> 💡 **Protocol versions** — Revision **2026-07-28** makes MCP stateless. It removes the `initialize` / `notifications/initialized` handshake and protocol-level sessions. Each request carries the protocol version and client capabilities in `_meta`. Servers must implement `server/discover` and no longer initiate requests to clients, using MRTR instead. Sections 9.1–9.4 follow this revision. Many production servers still use **2025-11-25**. Sections [9.1](9.1_protocol_design.md) and [9.2](9.2_transport.md) explain how to probe for it and fall back. The MiniHarness client in [Section 9.5](9.5_miniharness_mcp.md) still uses the legacy handshake.

## Problems MCP Solves

Before MCP, each agent framework defined its own tool interface and transport, so developers had to write a separate integration for each framework. With a common protocol, one MCP server can serve any framework that supports MCP.

## Industry Adoption

- **Anthropic Claude**: The first to support MCP
- **OpenAI ChatGPT**: Subsequently added MCP support
- **Google Gemini**: The Gemini API supports [connections to remote MCP servers](https://ai.google.dev/gemini-api/docs/function-calling). Google also provides [official MCP servers](https://cloud.google.com/blog/products/ai-machine-learning/announcing-official-mcp-support-for-google-services) for its own services.
- **Open source community**: The [official MCP Registry](https://registry.modelcontextprotocol.io/) lists publicly available MCP servers
- **Enterprise applications**: Slack, Notion, GitHub, and others offer official MCP servers.

## Chapter Focus

This chapter complements the [*Claude Technical Guide*](https://baohua.ai/books/claude_guide/en/04_mcp/index.html) by examining how a harness integrates MCP. It covers protocol integration, transports, server development, and system-level integration patterns, then connects an MCP client to MiniHarness.

## Key Questions

1. **How does a harness integrate MCP?** How does it negotiate protocol versions and capabilities, and handle calls with unknown outcomes?
2. **Which transport fits a production deployment?** How should clients choose between stdio and Streamable HTTP, probe for protocol versions, and support older servers that require a handshake or the deprecated HTTP+SSE transport?
3. **How do you develop an MCP server?** Which features are required, and which are optional?
4. **How can a harness efficiently integrate many MCP servers?** How should you design dynamic discovery, caching, permissions, approvals, and auditing?

## Key Concepts at a Glance

- **Host/client/server model**: The agent and large language model (LLM) run inside the host. The host manages each MCP client as a protocol component with an isolated connection to a single MCP server.
- **Three primitives**: Tools (callable functions), Resources (accessible data), and Prompts (prompt templates)
- **Stateless requests** (as of 2026-07-28): There is no handshake. Each request carries the protocol version and client capabilities in `params._meta`. Servers must not infer state from previous requests on the same connection.
- **Input requests (MRTR)**: As of 2026-07-28, a server that needs more input returns `resultType: "input_required"` and `inputRequests`. The client collects the input and retries the original request with `inputResponses`.
- **Response streams**: Servers can use SSE to send notifications such as progress updates before the final response.
- **Schema caching**: Reduces the network overhead of repeated tool discovery by clients. List results from methods such as `tools/list` provide freshness hints through `ttlMs` and `cacheScope`.
- **Authorization gateway**: Controls and audits access between agents and servers.

## Key Terms

| Term | Meaning |
|------|------|
| Client | The party that makes MCP requests, typically an agent framework |
| Server | The party that serves MCP requests and provides Tools, Resources, and Prompts |
| Tools | Callable functions provided by a server |
| Resources | Accessible data or content |
| Prompts | Predefined prompt templates |
| Schema | The JSON Schema definitions of a tool’s input and output (`inputSchema` and `outputSchema`) |
| Sampling | A server asks a client to sample from an LLM on its behalf. **Deprecated** (available for at least 12 months after deprecation). New implementations should call the model provider’s API directly. |
| Roots | Directories the client declares accessible to the server. **Deprecated** (available for at least 12 months after deprecation). New implementations should pass directories and files through tool arguments or resource URIs. |
| `_meta` | A metadata field in the request parameters that carries per-request information such as the protocol version and client capabilities |
| `server/discover` | A discovery method that servers must implement. It returns supported versions, capabilities, and caching hints in a single response. Clients can call it as needed. |
| `resultType` | A required type tag on every result. Its value is either `complete` or `input_required`. |
| MRTR | A mechanism by which a server requests input with an `input_required` result and the client retries the original request after supplying the missing input |

## Connections to Other Chapters

- **Chapter 7 (Model Integration and Output Governance)**: MCP servers can execute the tool calls a model issues.
- **Chapter 8 (Task Orchestration)**: MCP servers provide the capabilities needed to execute tasks.
- **Chapter 10 (Building for Production)**: Configuration, caching, and cost management
- **Chapter 11 (Reliability Engineering)**: MCP error handling and fallback strategies

## Learning Resources

- Official MCP documentation: https://modelcontextprotocol.io
- [Official MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [Official reference servers](https://github.com/modelcontextprotocol/servers)

## Chapter Outline

- 9.1: Designing MCP Integration for a Harness
- 9.2: The Transport Layer: stdio and Streamable HTTP
- 9.3: Developing an MCP Server
- 9.4: MCP Integration Patterns for Harnesses
- 9.5: Hands-On: Integrating MCP into MiniHarness
