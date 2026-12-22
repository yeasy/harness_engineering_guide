# 第九章：MCP 与工具生态集成

Model Context Protocol(MCP)是 Anthropic 在 2024 年 11 月推出的开放协议，规定智能体应用如何连接外部工具、数据和提示词模板，现已被 OpenAI 和 Google 等厂商采用。

> 💡 **协议版本说明**：MCP 当前修订版是 **2026-07-28**，它把协议改成了无状态：移除 `initialize` / `notifications/initialized` 握手与协议级会话，协议版本和客户端能力随每个请求在 `_meta` 中传递，Server 必须实现 `server/discover`，并且不再主动向客户端发起请求（改用 MRTR）。9.1–9.4 按该修订版编写。现网大量服务端仍使用 **2025-11-25** 修订版，探测与回退方法见 [9.1](9.1_protocol_design.md) 和 [9.2](9.2_transport.md)；[9.5](9.5_miniharness_mcp.md) 的 MiniHarness 目前仍走旧版握手。

## MCP 解决的问题

MCP 出现之前，各智能体框架自行定义工具接口和传输方式，同一个工具要为不同框架编写多套集成代码。有了统一协议，一个 MCP Server 可以供任何支持 MCP 的框架使用。

## 行业采纳情况

- **Anthropic Claude**：率先推出 MCP 支持
- **OpenAI ChatGPT**：随后跟进支持 MCP
- **Google Gemini**：Gemini API 支持[连接远程 MCP Server](https://ai.google.dev/gemini-api/docs/function-calling)，Google 也为自家服务提供[官方 MCP Server](https://cloud.google.com/blog/products/ai-machine-learning/announcing-official-mcp-support-for-google-services)
- **开源社区**：公开的 MCP Server 可在[官方 MCP Registry](https://registry.modelcontextprotocol.io/) 中查找
- **企业应用**：Slack、Notion、GitHub 等已提供官方 MCP Server

## 本章的定位

本章依次讨论协议集成、传输层、服务端开发和系统级集成模式，最后在 MiniHarness 中接入 MCP 客户端。本章与[《Claude 技术指南》](https://baohua.ai/books/claude_guide/04_mcp/index.html)中的 MCP 章节互补，侧重 Harness 框架中的工程实现。

## 核心问题

1. **Harness 如何接入 MCP？** 协议版本与能力如何协商，结果未知的调用如何处理？
2. **如何在生产环境中可靠地传输 MCP 消息？** stdio 与 Streamable HTTP 如何取舍，面对仍停留在握手模型的旧 Server（以及已弃用的 HTTP+SSE 传输）如何做版本探测与降级？
3. **如何开发一个 MCP Server？** 什么是必要的，什么是可选的？
4. **Harness 如何高效地集成大量 MCP Server？** 动态发现、缓存、权限、审批与审计如何设计？

## 关键概念预览

- **Host/Client/Server 模型**：Agent/LLM 运行在 Host 内，MCP Client 是 Host 管理的协议组件，并与单个 MCP Server 建立隔离连接
- **三种原语**：Tools（可调用的函数）、Resources（可访问的数据）、Prompts（提示词模板）
- **无状态请求**（2026-07-28 起）：没有握手，协议版本与客户端能力随每个请求在 `params._meta` 中传递；Server 不得从同一连接上的历史请求推断状态
- **输入请求（MRTR）**：2026-07-28 起 Server 需要补充输入时返回 `resultType: "input_required"` 与 `inputRequests`，由 Client 收集输入后带 `inputResponses` 重试原请求
- **响应流**：Server 可以用 SSE 在最终响应之前发送进度等通知
- **Schema 缓存**：减少客户端重复发现工具的网络开销；`tools/list` 等列表结果用 `ttlMs`、`cacheScope` 给出新鲜度提示
- **权限网关**：在 Agent 和 Server 间的访问控制和审计

## 章节关键术语

| 术语 | 含义 |
|------|------|
| Client | MCP 协议中的请求方，通常是智能体框架 |
| Server | MCP 协议中的服务方，提供 Tools/Resources/Prompts |
| Tools | 可调用的函数，由 Server 提供 |
| Resources | 可访问的数据或内容资源 |
| Prompts | 预定义的提示词模板 |
| Schema | 工具输入与输出的 JSON Schema 定义（`inputSchema`、`outputSchema`） |
| Sampling | 由 Server 请求 Client 代为进行 LLM 采样；**已弃用**（至少 12 个月内仍可用，新实现建议直接调用模型提供方 API） |
| Roots | Client 向 Server 声明的可访问目录；**已弃用**（至少 12 个月内仍可用，新实现建议改为通过工具参数或资源 URI 传入目录与文件） |
| `_meta` | 请求参数中的元数据字段，承载协议版本、客户端能力等每请求信息 |
| `server/discover` | Server 必须实现的发现方法，一次返回支持版本、能力与缓存提示，Client 可按需调用 |
| `resultType` | 每个结果必须携带的类型标记，取值为 `complete` 或 `input_required` |
| MRTR | Server 以 `input_required` 结果索取输入、Client 补齐后重试原请求的机制 |

## 与其他章节的关联

- **第 7 章（模型集成与输出治理）**：模型发出的工具调用可以由 MCP Server 执行
- **第 8 章（任务编排）**：MCP Server 为任务提供执行能力
- **第 10 章（生产级构建）**：配置、缓存与成本管理
- **第 11 章（可靠性工程）**：MCP 错误处理、降级策略

## 学习资源

- 官方 MCP 文档：https://modelcontextprotocol.io
- [官方 MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [官方参考 Server](https://github.com/modelcontextprotocol/servers)

## 本章结构

- 9.1：Harness 中的 MCP 集成设计
- 9.2：传输层：stdio 与 Streamable HTTP
- 9.3：MCP 服务端开发
- 9.4：Harness 中的 MCP 集成模式
- 9.5：实战：为 MiniHarness 集成 MCP
