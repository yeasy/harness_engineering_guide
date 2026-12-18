## 本章小结

本章讨论了 MCP 协议的架构、设计原理和工程实践，核心知识点总结如下。

### 核心知识点回顾

#### 9.1 Harness 中的 MCP 集成设计

（MCP 协议基础已移交[《Claude 技术指南》第四章](https://baohua.ai/books/claude_guide/04_mcp/index.html)，本节仅回顾理解集成设计所需的要点。）

**MCP 的核心定义**：

- Host/Client/Server 模型：Agent/LLM 运行在 Host 内；MCP Client 是 Host 管理的协议组件，并与单个 Server 建立隔离连接
- JSON-RPC 2.0：所有消息基于标准 JSON-RPC
- 三种原语：Tools、Resources、Prompts
- 无状态：协议没有 `initialize` 握手，每个请求在 `params._meta` 中自带 `io.modelcontextprotocol/protocolVersion` 与 `io.modelcontextprotocol/clientCapabilities`；Server 不得从同一连接上的历史请求推断状态，跨请求的状态必须是客户端每次显式传入的标识符
- 一次性发现：`server/discover` 用一次调用返回 `supportedVersions`、`capabilities`、`ttlMs`、`cacheScope` 以及可选的 `instructions`，Server 必须实现，客户端可选调用

**为什么 MCP 成为行业标准**：

1. 解决工具集成的碎片化（一个工具一套集成）
2. 降低成本：工具开发者写一次，所有框架都能用
3. 支持分布式：localhost 和远程都支持
4. 服务端可向客户端索取输入：2026-07-28 起通过 MRTR 返回 `input_required` 结果，Server 主动发起的采样(sampling)已弃用

**三种原语详解**：

| 原语 | 用途 | 示例 |
|------|------|------|
| Tools | 可调用的函数/服务 | fetch_weather, send_email, query_db |
| Resources | 可读取的数据 | 文件、数据库记录、网页 |
| Prompts | 提示词模板 | code_review_template, translation_template |

**设计哲学**：

- 极简主义：只有三个原语，覆盖 99%的用例
- Schema 为中心：所有定义都是 JSON Schema
- 标准边界：stdio 与 Streamable HTTP 是规范化传输；HTTP 授权按 MCP 授权规范，stdio 凭据由宿主进程/环境提供
- 流式能力：支持大型数据的分块传输

#### 9.2 传输层：stdio 与 Streamable HTTP

**标准传输方式对比**：

| 特性 | stdio | Streamable HTTP |
|------|-------|-----------------|
| 架构 | 本地进程 | 单端点 POST，响应可为 JSON 或按请求范围的 SSE |
| 延迟 | <1ms | <100ms |
| 部署 | 本地 | 网络 |
| 扩展性 | 单 C 单 S | 单 S 多 C |
| 复杂度 | 最低 | 中等 |

**选择决策**：

- 本地开发/单机 → **stdio**
- 网络部署/多 Client → **Streamable HTTP** （标准 MCP 传输方式）

**连接管理**：

- stdio：使用进程池避免重复启动
- HTTP：使用 aiohttp 的连接池和限制
- 请求头：每个 POST 必须带 `MCP-Protocol-Version`（须与 `_meta` 中的版本一致，否则返回 `-32020` 并 HTTP 400）与 `Mcp-Method`；`tools/call`、`resources/read`、`prompts/get` 还必须带 `Mcp-Name`；`Accept` 必须同时列出 `application/json` 与 `text/event-stream`
- 无会话、无续传：协议层不再有 GET 常驻流、`Mcp-Session-Id` 及其 DELETE 终止，也不再支持 `Last-Event-ID` 续传；关闭 SSE 响应流即表示取消
- 长期通知：客户端 POST `subscriptions/listen` 换取一条长期 SSE 流，只承载订阅的通知类型，其通知的 `_meta` 带 `io.modelcontextprotocol/subscriptionId`；进度、消息（message）等请求范围内的通知不走这条流
- HTTP 授权：按 MCP 授权规范使用 OAuth 2.1、受保护资源元数据、PKCE 等机制；stdio 传输从宿主环境获取凭据

**关键代码**：

```python
# stdio客户端
client = StdioMCPClient("/path/to/server")
client.start()
client.discover()
response = client.send_request("tools/list")

# Streamable HTTP客户端
client = StreamableHttpMCPClient("http://localhost:8000")
await client.connect()
response = await client.send_request("tools/list")
```

#### 9.3 MCP 服务端开发

**开发步骤**：

1. 定义工具(Tools)
2. 定义资源(Resources)
3. 定义提示词(Prompts)
4. 实现处理器
5. 选择传输方式启动

**关键代码框架**：

```text
class MCPServerBase:
    def register_tool(name, description, input_schema, handler)
    def register_resource(uri, name, description, mime_type, reader)
    def register_prompt(name, description, arguments, generator)
    async def handle_request(request)
```

**工具定义的最佳实践**：

- inputSchema 必须是完整的 JSON Schema
- description 应该清晰且可被 LLM 理解
- 支持可选参数提高灵活性

**资源定义的最佳实践**：

- URI 应该结构化：`scheme://path/to/resource`
- 支持列表和读取操作
- 大文件应该支持流式传输

**错误处理**：

- 所有错误都应该返回 JSON-RPC 2.0 错误格式
- 提供有意义的错误消息
- 记录 Server 端的错误日志
- 请求缺少必填的 `_meta` 字段：返回 `-32602`（Streamable HTTP 下同时返回 HTTP 400）
- 需要客户端未声明的能力：返回 `MissingRequiredClientCapabilityError`（`-32021`，HTTP 400），并在 `data.requiredCapabilities` 中列出所需能力
- 未知方法：返回 `-32601`（HTTP 404）；不支持的协议版本：返回 `UnsupportedProtocolVersionError`（`-32022`，HTTP 400），并列出 Server 支持的版本
- 资源不存在：返回 `-32602`；客户端仍应接受旧 Server 返回的 `-32002`

#### 9.4 Harness 中的 MCP 集成模式

**系统级集成的五大问题**：

1. **动态发现**：MCPToolRegistry

   - 自动发现所有 Server 的工具
   - 构建 tool → servers 的映射
   - 支持定期重新发现

2. **Schema 缓存**：多层缓存

   - L1：内存缓存（热工具）
   - L2：磁盘缓存（所有工具）
   - L3：远程缓存(Redis)
   - 可减少重复工具描述带来的 Token 消耗

3. **权限隔离**：PermissionGateway

   - 为 Agent 注册权限
   - 检查 Tool 调用权限
   - 高风险操作需要人工审批

4. **审计追踪**：完整的调用日志

   - 记录所有 Tool 调用
   - 包含 Agent ID、参数、结果
   - 支持导出用于合规性

5. **错误降级**：FallbackHandler

   - Server 故障时使用备选方案
   - 灰度发布和 AB 测试
   - 金丝雀部署支持

**关键代码**：

```python
# 注册Server
registry = MCPToolRegistry()
await registry.register_server(MCPServerConfig(...))

# 发现工具
tools_by_server = await registry.discover_tools()

# 调用工具
success, result = await registry.call_tool(
    tool_name, arguments, agent_id
)
```

#### 9.5 MiniHarness 的 MCP 集成实现

**架构设计**：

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

**核心组件**：

1. **ToolSchemaCache**：管理 Schema 的缓存

   - 支持内存和磁盘存储
   - TTL 自动过期
   - 缓存命中率统计

2. **MCPToolRegistry**：工具注册和发现

   - 维护 Server 配置和 Client
   - 映射 tool → servers
   - 路由工具调用

3. **MCPToolAdapter**：LLM 适配层

   - 将 MCP 工具转换为 LLM 格式
   - 处理输入解析
   - 错误处理

4. **MiniHarnessWithMCP**：集成入口

   - 初始化所有组件
   - 提供统一的 API
   - 统计和监控

**关键方法**：

```python
harness = MiniHarnessWithMCP()
await harness.initialize()

# 获取工具
tools = await harness.get_tools_for_agent()

# 调用工具
result = await harness.process_tool_call(
    tool_name, tool_input, agent_id
)
```

### 本章在 Harness 中的地位

#### 架构地位

MCP 在 Harness 架构中的位置如下：

```yaml
L1: 协议 (MCP规范)
  ↓
L2: 传输 (stdio / Streamable HTTP)
  ↓
L3: Server (工具/资源/提示词实现)
  ↓
L4: 集成 (Registry / Cache / Permission)
  ↓
L5: 应用 (MiniHarness / Agent)
```

#### 与其他章节的关联

- **←第 8 章**：任务编排为 MCP 工具提供执行框架
- **第 9 章**：MCP 提供工具生态
- **→第 10 章**：Schema 缓存、权限等是生产级需求
- **→第 11 章**：MCP 故障时的容错和降级

### 重要数据指标

#### 性能指标

（以下为示意量级的设计目标，实际数值取决于工具数量、Schema 大小与缓存命中率，见 9.4/9.5 的讨论。）

| 指标 | 示例量级 | 备注 |
|------|-----|------|
| Schema 缓存命中率 | 95%+ | 热工具快速发现 |
| 工具发现延迟（缓存） | <5ms | vs 无缓存 200-500ms |
| 工具发现请求数 | 取决于负载 | 命中 Schema 缓存时省去重复查询 |
| 连接复用率 | 90%+ | 减少 TCP 握手 |

#### 可靠性指标

| 指标 | 目标 | 说明 |
|------|------|------|
| Tool 调用成功率 | 99.9% | 第一次成功 |
| 降级成功率 | 98%+ | Server 故障时 |
| 审计日志覆盖 | 100% | 所有调用都被记录 |
| 权限检查覆盖 | 100% | 无权限调用被拦截 |

### 常见问题与最佳实践

#### Q1: Schema 缓存多久失效？

**答**：MCP 2026-07-28 修订版要求 Server 在 `tools/list` 等结果中返回 `ttlMs` 与 `cacheScope`，客户端应优先采用这两个值；`cacheScope` 为 `"private"` 的结果不能跨用户共享。面对 2025-11-25 及更早的 Server（不返回这两个字段）时，建议设置为 3600 秒（1 小时），可以根据工具变更频率调整。如果工具频繁更新，可以缩短到 600 秒，如果很少更新可以延长到 86400 秒（1 天）。

#### Q2: 如何处理 MCP Server 的认证？

**答**：

1. **API Key**：在 HTTP 头中传递 `Authorization: Bearer <key>`
2. **OAuth**：HTTP Server 应按 MCP 授权规范暴露 Protected Resource Metadata；客户端从 `WWW-Authenticate` challenge 发现授权服务器，并在 token 请求中带 `resource`；OAuth 2.0 动态客户端注册（DCR）已标记废弃，新实现优先使用 Client ID Metadata Documents
3. **mTLS**：在 HTTP Client 中配置证书
4. **Custom**：Server 可以定义任何认证方式

#### Q3: 如何优化 Schema 缓存的命中率？

**答**：

1. 预热热工具 Schema（应用启动时）
2. 根据访问频率调整 TTL
3. 使用多层缓存（内存→磁盘→远程）
4. 定期分析缓存统计并优化

#### Q4: 权限如何与 SSO 系统集成？

**答**：

```python
# 从SSO获取Agent的权限
async def load_permissions_from_sso(agent_id: str):
    sso_response = await sso_client.get_user_permissions(agent_id)
    gateway.register_permission(agent_id, sso_response['tools'])
```

#### Q5: 如何处理 Server 版本升级时的兼容性？

**答**：

1. 客户端先按当前版本发请求；HTTP 传输下若收到 400，检查响应体：能识别的现代 JSON-RPC 错误说明 Server 是新版（据此纠正后重试），响应体为空或无法识别则回退到 `initialize` 握手
2. stdio 传输下用 `server/discover` 探测：能正常返回说明 Server 支持新版，否则回退到握手
3. 兼容旧 Server：结果缺 `resultType` 时按 `"complete"` 处理，资源不存在的 `-32002` 仍需接受
4. 只支持新版的 Server 收到旧流量时：对端点上的 GET/DELETE 返回 `405 Method Not Allowed`，忽略 `Mcp-Session-Id` 与 `Last-Event-ID`
5. Roots、Sampling、Logging 已标记弃用，至少 12 个月内仍然可用；HTTP+SSE 传输的最早移除时间是 SEP-2596 定稿后三个月，应优先迁移。弃用期内新旧两条路径都要能跑通
6. 缓存 Schema 的哈希值检测变更，版本变更时重新发现工具，并支持多版本 Server 并行运行

### 关键代码片段速查

#### 构造带元数据的请求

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

#### 处理 input_required（MRTR）

```python
result = await send(request)
if result.get("resultType") == "input_required":
    params = dict(request["params"])
    params["inputResponses"] = {
        key: await resolve(req)
        for key, req in result.get("inputRequests", {}).items()
    }
    if "requestState" in result:
        # requestState 对客户端不透明，原样回传，不解析也不修改
        params["requestState"] = result["requestState"]
    # 重试必须使用不同的 JSON-RPC id
    result = await send({**request, "id": 2, "params": params})
```

#### 添加 MCP Server

```python
await registry.add_server(MCPServerConfig(
    server_id="my_server",
    server_name="My Tool Server",
    transport_type="streamable_http",
    endpoint="http://localhost:8000",
))
```

#### 发现和获取工具

```python
await registry.discover_tools()
schema = await registry.get_tool_schema("my_tool")
tools = await adapter.get_available_tools()
```

#### 调用工具

```python
success, result, error = await registry.call_tool(
    "my_tool", {"param": "value"}, agent_id="agent1"
)
```

#### 检查缓存统计

```python
stats = harness.get_stats()
print(f"Cache hit rate: {stats['schema_cache']}")
```

### 扩展方向

#### 短期优化

1. 实现工具优先级和限流
2. 添加工具使用统计
3. 支持工具分组和命名空间
4. 实现工具版本管理

#### 长期规划

1. 分布式 Schema 缓存(Redis)
2. 智能体间工具共享
3. 工具市场和推荐系统
4. 自动工具优化（基于使用模式）
5. 多语言 MCP SDK

### 本章总结

本章从协议的设计哲学（三个原语）、传输方式的选择、Server 的实现、Harness 级别的集成模式，一直讲到 MiniHarness 中的完整代码实现，构成一套完整的工具生态管理方法。

**关键成果**：

- 理解 MCP 为什么成为行业标准
- 掌握三种原语的设计和使用
- 理解无状态协议模型：每个请求在 `_meta` 中自带协议版本与客户端能力、`server/discover` 一次性获取 Server 信息、MRTR（Server 返回 `input_required` 结果，客户端补齐输入后以新的请求 id 重试）承载需要客户端输入的场景
- 学会选择合适的传输方式，并能与仍在使用 `initialize` 握手模型的旧 Server 互通
- 实现完整的 MCP Server
- 在 Harness 中集成多个 Server
- Schema 缓存可以显著提升性能
- 权限和审计确保企业级安全

这些内容是后续章节讨论性能优化（第 10 章）和可靠性保障（第 11 章）的基础。MCP 的标准化使智能体系统能够方便地集成来自任何供应商的工具。
