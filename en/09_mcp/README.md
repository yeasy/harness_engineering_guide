# Chapter 9: MCP and Tool Ecosystem Integration

Anthropic introduced the Model Context Protocol (MCP) in November 2024. Its adoption by OpenAI and Google helped establish it as an industry standard. MCP gives agents a common interface to external services, reducing the need for custom integrations.

> 💡 **Protocol versions** — Revision **2026-07-28** makes MCP stateless. It removes the `initialize` / `notifications/initialized` handshake and protocol-level sessions. Each request carries the protocol version and client capabilities in `_meta`. Servers must implement `server/discover` and use MRTR in place of server-initiated requests. Roots, Sampling, and Logging are **deprecated** and remain available for a transition period of at least 12 months.
>
> [Section 9.1](9.1_protocol_design.md) covers negotiation, discovery, and the order in which clients probe for older protocols. Sections 9.2–9.4 use the same revision. Many production servers still use **2025-11-25**. Each section opens with a compatibility note.

## Problems MCP Solves

Before MCP, each agent framework had to define its own tool-calling interface. This led to three problems:

1. **Duplicate development work**: Developers had to write separate integrations for the same tool across frameworks.
2. **Inconsistent standards**: Tool definitions and transports varied widely across frameworks.
3. **A fragmented ecosystem**: Tool developers struggled to reach framework users, and users struggled to integrate the tools they needed.

MCP addresses these problems with a common protocol specification. A single MCP server can serve any agent framework that supports MCP.

## Industry Adoption

- **Anthropic Claude**: The first to support MCP
- **OpenAI ChatGPT**: Subsequently added MCP support
- **Google Gemini**: The Gemini API supports [connections to remote MCP servers](https://ai.google.dev/gemini-api/docs/function-calling). Google also provides [official MCP servers](https://cloud.google.com/blog/products/ai-machine-learning/announcing-official-mcp-support-for-google-services) for its own services.
- **Open source community**: 200+ community-maintained MCP server implementations
- **Enterprise applications**: Slack, Notion, GitHub, and others offer official MCP servers.

## Chapter Focus

This chapter complements the [*Claude Technical Guide*](https://baohua.ai/books/claude_guide/en/04_mcp/index.html) by examining how a harness integrates MCP. It covers protocol design, transports, server development, and integration patterns, then implements a complete MCP client in MiniHarness.

## Key Questions

1. **What design principles underlie MCP?** Why use a client/server model and three primitives?
2. **Which transport fits a production deployment?** How should clients choose between stdio and Streamable HTTP, probe for protocol versions, and support older servers that require a handshake or the deprecated HTTP+SSE transport?
3. **How do you develop an MCP server?** Which features are required, and which are optional?
4. **How can a harness efficiently integrate many MCP servers?** How should you design dynamic discovery, caching, and permission management?
5. **What should you consider for enterprise deployments?** Topics include auditing, single sign-on (SSO), and gateways.

## Learning Path

1. 9.1 Understand the core design of MCP
2. 9.2 Understand the trade-offs between transports
3. 9.3 Learn how to develop an MCP server
4. 9.4 Explore harness-level integration patterns
5. 9.5 Implement the full integration in MiniHarness

## Chapter Progression

```yaml
Level 1: Protocol - Understand MCP's design principles
  ↓
Level 2: Transport - Choose the right transport
  ↓
Level 3: Service - Implement an MCP server
  ↓
Level 4: Integration - Integrate MCP at the harness level
  ↓
Level 5: Implementation - Complete code in MiniHarness
```

## Key Concepts at a Glance

- **Host/client/server model**: The agent and large language model (LLM) run inside the host. The host manages each MCP client as a protocol component with an isolated connection to a single MCP server.
- **Three primitives**: Tools (callable functions), Resources (accessible data), and Prompts (prompt templates)
- **Stateless requests** (as of 2026-07-28): There is no handshake. Each request carries the protocol version and client capabilities in `params._meta`. Servers must not infer state from previous requests on the same connection.
- **Input requests (MRTR)**: As of 2026-07-28, servers no longer initiate JSON-RPC requests. Instead, they return `resultType: "input_required"` and `inputRequests`. The client collects the input and retries the original request with `inputResponses`. Clients that work with servers running revision 2025-11-25 or earlier must still support server-initiated sampling and elicitation requests.
- **Streaming**: Transfers large amounts of data in chunks.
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
| Schema | A JSON Schema definition for a tool, resource, or prompt |
| Sampling | A server asks a client to sample from an LLM on its behalf. **Deprecated** (available for at least 12 months after deprecation). New implementations should call the model provider’s API directly. |
| Roots | Root directories or base paths for resources. **Deprecated** (available for at least 12 months after deprecation). New implementations should pass directories and files through tool arguments or resource URIs. |
| `_meta` | A metadata field in the request parameters that carries per-request information such as the protocol version and client capabilities |
| `server/discover` | A discovery method that servers must implement. It returns supported versions, capabilities, and caching hints in a single response. Clients can call it as needed. |
| `resultType` | A required type tag on every result. Its value is either `complete` or `input_required`. |
| MRTR | A mechanism by which a server requests input with an `input_required` result and the client retries the original request after supplying the missing input |

## Connections to Other Chapters

- **Chapter 7 (Model Integration and Output Governance)**: MCP provides the infrastructure for tool calls.
- **Chapter 8 (Task Orchestration)**: MCP servers provide the capabilities needed to execute tasks.
- **Chapter 10 (Building for Production)**: Enterprise requirements such as caching and permission management
- **Chapter 11 (Reliability Engineering)**: MCP error handling and fallback strategies

## Learning Resources

- Official MCP documentation: https://modelcontextprotocol.io
- The MCPTool implementation in Claude Code
- MCP integration code in OpenClaw
- Open source MCP server example repository

## Chapter Outline

- 9.1: Designing MCP Integration for a Harness
- 9.2: The Transport Layer: stdio and Streamable HTTP
- 9.3: Developing an MCP Server
- 9.4: MCP Integration Patterns for Harnesses
- 9.5: Hands-On: Integrating MCP into MiniHarness
