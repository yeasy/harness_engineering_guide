## 附录 D：MiniHarness 实战项目

MiniHarness 是本书的配套项目，用 Python 实现了一个小型 Agent Harness。源代码位于 `lab/` 目录。

### 项目概览

项目覆盖工具调用、记忆、编排、MCP、可观测性、安全防护（权限、路径校验、护栏）和测试，用于对照各章理解实现。它是教学代码，没有实现第 12.2.3 节的沙箱，不能直接用于生产。

### 工作原理

`examples/simple_agent.py` 用约 380 行代码实现了一个可运行的 Agent，展示 Harness 的核心循环：

```mermaid
flowchart TD
    A["用户输入"] --> B["LLM 推理(流式响应)"]
    B -->|"返回文本"| C["输出给用户"]
    B -->|"返回 tool_call"| D["HarnessApplication<br/>权限 / 重试 / 检查点"]
    D --> E["工具执行<br/>本地或 MCP"]
    E -->|"工具结果反馈"| B

    style A fill:#e8f5e9,stroke:#388e3c
    style B fill:#e3f2fd,stroke:#1565c0
    style C fill:#f3e5f5,stroke:#7b1fa2
    style D fill:#fff3e0,stroke:#ffb74d
```

关键组件对应关系：

| 示例中的代码 | MiniHarness 模块 | 书中章节 |
|-------------|-----------------|---------|
| `LLMClient` | `models/provider.py` → `OpenAIProvider` | 第 7 章 |
| `ToolRegistry` + `FileReadTool` | `tools/registry.py` + `tools/builtin.py` | 第 5 章 |
| `HarnessApplication` | `application.py` | 第 4、9、11、12 章的集成边界 |
| 工具调用检查点 | `runtime/checkpoint.py` | 第 11 章 |
| `SimpleAgent.run()` 循环 | `runtime/engine.py` → `RuntimeEngine` | 第 4 章 |
| 流式事件输出 | `runtime/events.py` | 第 4 章 |

### 目录结构

MiniHarness 项目的完整目录结构：

```mermaid
graph TD
    A["harness_engineering_guide/"]

    A --> B["lab/"]

    B --> B1["<b>pyproject.toml</b><br/>项目配置"]
    B --> B2["<b>README.md</b><br/>项目说明"]

    B --> B3["<b>mini_harness/</b><br/>主包"]

    B3 --> B3a["__init__.py"]
    B3 --> B3b["application.py"]

    B3 --> C1["<b>core/</b><br/>核心模块第2章"]
    C1 --> C1a["__init__.py"]
    C1 --> C1b["message.py"]
    C1 --> C1c["tool.py"]
    C1 --> C1d["agent.py"]
    C1 --> C1e["event.py"]

    B3 --> C2["<b>runtime/</b><br/>运行时模块第4章"]
    C2 --> C2a["__init__.py"]
    C2 --> C2b["engine.py"]
    C2 --> C2c["models.py"]
    C2 --> C2d["events.py"]
    C2 --> C2e["checkpoint.py"]

    B3 --> C3["<b>tools/</b><br/>工具层第5章"]
    C3 --> C3a["__init__.py"]
    C3 --> C3b["registry.py"]
    C3 --> C3c["builtin.py"]

    B3 --> C4["<b>memory/</b><br/>记忆层第6章"]
    C4 --> C4a["__init__.py"]
    C4 --> C4b["storage.py"]
    C4 --> C4c["context.py"]
    C4 --> C4d["consolidation.py"]

    B3 --> C5["<b>models/</b><br/>模型层第7章"]
    C5 --> C5a["__init__.py"]
    C5 --> C5b["provider.py"]
    C5 --> C5c["parser.py"]
    C5 --> C5d["quality.py"]

    B3 --> C6["<b>orchestration/</b><br/>编排层第8章"]
    C6 --> C6a["__init__.py"]
    C6 --> C6b["engine.py"]
    C6 --> C6c["planner.py"]

    B3 --> C7["<b>mcp/</b><br/>MCP集成第9章"]
    C7 --> C7a["__init__.py"]
    C7 --> C7b["client.py"]
    C7 --> C7c["transports.py"]
    C7 --> C7d["auth.py"]
    C7 --> C7e["integration.py"]

    B3 --> C8["<b>reliability/</b><br/>可观测性和可靠性第11章"]
    C8 --> C8a["__init__.py"]
    C8 --> C8b["tracing.py"]
    C8 --> C8c["monitoring.py"]
    C8 --> C8d["logging.py"]
    C8 --> C8e["resilience.py"]
    C8 --> C8f["redaction.py"]

    B3 --> C9["<b>security/</b><br/>安全防护第12章"]
    C9 --> C9a["__init__.py"]
    C9 --> C9b["permissions.py"]
    C9 --> C9c["path_validator.py"]
    C9 --> C9d["guardrails.py"]
    C9 --> C9e["secure_executor.py"]

    B3 --> C10["<b>utils/</b><br/>工具函数第10章"]
    C10 --> C10a["__init__.py"]
    C10 --> C10b["config.py"]

    B --> D["<b>examples/</b><br/>使用示例"]
    D --> D1["simple_agent.py"]
    D --> D2["streamable_http_transport.py"]

    B --> E["<b>tests/</b><br/>测试套件第13章"]
    E --> E1["../conftest.py"]
    E --> E2["unit/"]
    E2 --> E2a["test_core.py"]
    E2 --> E2b["test_tools.py"]
    E2 --> E2c["test_memory.py"]
    E2 --> E2d["test_models.py"]
    E2 --> E2e["test_orchestration.py"]
    E2 --> E2m["test_planner.py"]
    E2 --> E2f["test_mcp.py"]
    E2 --> E2g["test_reliability.py"]
    E2 --> E2h["test_security.py"]
    E2 --> E2i["test_checkpoint_store.py"]
    E2 --> E2j["test_project_configuration.py"]
    E2 --> E2k["test_render_mermaid.py"]
    E2 --> E2l["test_verify_artifacts.py"]
    E --> E3["integration/"]
    E3 --> E3a["test_runtime.py"]
    E3 --> E3b["test_application.py"]
    E3 --> E3c["test_mcp_lifecycle.py"]
    E3 --> E3d["test_simple_agent.py"]
    E --> E4["fakes/<br/>测试替身"]
    E4 --> E4a["mcp_server.py"]
    E4 --> E4b["mcp_clients.py"]

    style A fill:#e3f2fd
    style B3 fill:#fff3e0
    style E fill:#f3e5f5
    style D fill:#c8e6c9
```

### 核心模块代码索引

#### 0. 应用组合入口

`mini_harness/application.py`

**关键类**：`HarnessApplication`

**主要方法**：

- `prepare_context()`: 组装记忆上下文，事件只记录长度而不记录正文
- `execute_tool()`: 让本地与 MCP 工具共用权限、护栏、重试、事件和检查点
- `list_tools()`: 向模型适配层提供本地工具 Schema

#### 1. 消息和事件

`mini_harness/core/message.py`、`mini_harness/core/event.py`

**关键类**：`Message`、`Event`

**主要方法**：

- `Message.to_dict()`、`Message.from_dict()`: 消息的序列化与还原
- `Event.to_dict()`: 事件序列化；事件类型见 `EventType`

**对应章节**：第 2 章

#### 2. Tool 基类和智能体定义

`mini_harness/core/tool.py`、`mini_harness/core/agent.py`

**关键类**：`Tool`、`ToolResult`、`Agent`、`AgentState`

**主要方法**：

- `Tool.call()`: 执行工具，由子类实现
- `Tool.input_schema()`: 返回参数的 JSON Schema
- `Tool.check_permissions()`: 工具自身的权限检查

**对应章节**：第 2 章

#### 3. 运行时引擎

`mini_harness/runtime/engine.py`、`mini_harness/runtime/checkpoint.py`

**关键类**：`RuntimeEngine`、`JSONCheckpointStore`

**主要方法**：

- `run()`: 主智能体循环，生成运行时事件流
- `_infer()`: 模拟模型推理
- `_execute_tool()`: 执行工具调用并转换为 `ToolResultBlock`
- `JSONCheckpointStore.claim()`、`complete()`: 登记工具调用，并原子写入状态和可重放结果

**对应章节**：第 4 章；检查点见第 11 章

#### 4. 工具注册表

`mini_harness/tools/registry.py`

**关键类**：`ToolRegistry`

**主要方法**：

- `register()`: 注册工具
- `get()`: 获取工具
- `list_tools()`: 列出所有工具

**对应章节**：第 5 章

#### 5. 内置工具

`mini_harness/tools/builtin.py`

**关键类**：`BashTool`、`FileReadTool`、`FileWriteTool`、`ExecutionPipeline`

**主要方法**：

- 各工具的 `call()`: 执行工具
- `ExecutionPipeline.execute()`: 按流水线执行工具调用

**对应章节**：第 5 章

#### 6. 记忆存储

`mini_harness/memory/storage.py`、`mini_harness/memory/context.py`、`mini_harness/memory/consolidation.py`

**关键类**：`MemoryStore`、`MemoryEntry`、`ContextAssembler`、`ConsolidationEngine`

**主要方法**：

- `MemoryStore.save()`、`load()`、`search_by_tag()`: 保存、读取和检索长期记忆
- `ContextAssembler.assemble()`: 按查询组装上下文
- `ConsolidationEngine.consolidate()`: 整合记忆

**对应章节**：第 6 章

#### 7. 模型提供者

`mini_harness/models/provider.py`、`mini_harness/models/parser.py`、`mini_harness/models/quality.py`

**关键类**：`BaseProvider`、`OpenAIProvider`、`ClaudeProvider`、`ResponseParser`、`QualityGate`

**主要方法**：

- `complete()`、`stream()`、`complete_with_tools()`: 各提供者共用的调用接口
- `ResponseParser.parse_response()`: 解析模型输出
- `QualityGate.validate_tool_call()`: 校验工具调用

**对应章节**：第 7 章

#### 8. 编排引擎

`mini_harness/orchestration/engine.py`、`mini_harness/orchestration/planner.py`

**关键类**：`OrchestrationEngine`、`LLMPlanner`、`PlanValidator`

**主要方法**：

- `OrchestrationEngine.execute_workflow()`: 执行工作流
- `LLMPlanner.plan()`、`replan()`: 由模型生成任务图，失败后重新规划（8.1.5）
- `PlanValidator.validate()`: 校验任务图

**对应章节**：第 8 章

#### 9. MCP 集成

`mini_harness/mcp/client.py`、`mini_harness/mcp/transports.py`、`mini_harness/mcp/auth.py`、`mini_harness/mcp/integration.py`

**关键类**：`MCPClient`、`MCPToolRegistry`、`MCPToolAdapter`、`MiniHarnessWithMCP`

**主要方法**：

- `MCPClient.initialize()`、`call_tool()`、`close()`: 通过官方 SDK 管理 stdio 与 Streamable HTTP 连接
- `MCPToolRegistry.discover_tools()`: 发现工具并缓存 Schema
- `MCPToolAdapter.get_available_tools()`: 转换为 LLM 使用的工具格式

**对应章节**：第 9 章

#### 10. 生产化加固

`mini_harness/utils/config.py`

**关键类**：`Config`

**主要方法**：

- `Config.get_instance()`: 读取环境变量和 `.env`，返回配置单例

**对应章节**：第 10 章

#### 11. 可观测性和可靠性

`mini_harness/reliability/tracing.py`、`mini_harness/reliability/monitoring.py`、`mini_harness/reliability/logging.py`、`mini_harness/reliability/resilience.py`、`mini_harness/reliability/redaction.py`

**关键类**：`Span`、`TraceCollector`、`MonitoringSystem`、`StructuredLogger`、`RetryDecorator`、`CircuitBreaker`

**主要方法**：

- `trace_span()`、`TraceCollector.get_trace_tree()`: 记录和查看调用链
- `MonitoringSystem.record_execution()`、`check_health()`: 收集指标并检查健康状态
- `StructuredLogger.log_tool_call()`: 记录工具调用
- `CircuitBreaker.call()`: 通过熔断器调用函数
- `sanitize_observability_value()`: 对日志与追踪数据脱敏

**对应章节**：第 11 章

#### 12. 权限系统

`mini_harness/security/permissions.py`

**关键类**：

- `PermissionDecisionEngine`: 权限决策核心
- `PermissionPolicy`: 工具权限策略

**主要方法**：

- `decide()`: 返回权限决策(ALLOW/DENY/ASK_USER)
- `record_approval()`: 记录用户批准
- `get_audit_logs()`: 读取权限决策审计记录

**对应章节**：第 12.5.1 节节选自本文件；第 12.2 节是功能更完整的独立示例

#### 13. 路径校验

`mini_harness/security/path_validator.py`

**关键类**：`PathValidator`

**主要方法**：

- `validate()`: 5 层路径校验
  - 第 1 层 - 长度检查（内联在 `validate()` 中，超过 4096 字符即拒绝）
  - `_decode_all_encodings()`: 第 2 层 - URL 解码
  - `_normalize_unicode()`: 第 3 层 - Unicode 规范化
  - `_normalize_path()`: 第 4 层 - 路径规范化（`posixpath.normpath`，移除 `..` 与冗余分隔符）
  - `_resolve_and_check_boundaries()`: 第 5 层 - realpath + 边界检查

**对应章节**：第 12.5.2 节节选自本文件；第 12.4 节是独立的示例，额外拒绝兼容字符和未收敛的编码

#### 14. 护栏框架

`mini_harness/security/guardrails.py`、`mini_harness/security/secure_executor.py`

**关键类**：

- `DangerousCommandDetector`: 危险命令检测
- `SecureToolExecutor`: 串联权限决策、命令护栏、路径校验和用户批准

**主要方法**：

- `detect()`: 检测危险命令
- `get_reason()`: 返回危险命令命中的原因
- `SecureToolExecutor.execute()`: 检查通过后执行工具调用

**对应章节**：第 12.5.3、12.5.4 节；第 12.3 节是规则更严格的独立示例

#### 15. 评估系统

`lab/tests/`

**测试分层**：

- `unit/`: 单元测试，含安全测试
- `integration/`: 集成测试
- 仓库没有单独的端到端和性能测试

**对应章节**：第 13 章

### 快速开始

#### 安装与配置

```bash
# 克隆仓库
git clone https://github.com/yeasy/harness_engineering_guide.git
cd harness_engineering_guide/lab

# 创建虚拟环境并安装
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -e ".[dev]"
```

MiniHarness 兼容所有 OpenAI API 格式的 LLM 服务。复制 `.env.example` 并配置：

```bash
cp .env.example .env

# 支持的服务（任选其一）
# OpenAI 或其他兼容服务;simple_agent.py 使用 max_tokens 参数,所选模型须支持
read -rsp "LLM_API_KEY: " LLM_API_KEY; echo; export LLM_API_KEY
export LLM_BASE_URL="<BASE_URL>" LLM_MODEL="<MODEL_ID>"
# DeepSeek
export LLM_API_KEY="<LLM_API_KEY>" LLM_BASE_URL="https://api.deepseek.com" LLM_MODEL="deepseek-flash"
# Ollama 本地模型(无需付费 API Key)
export LLM_API_KEY="ollama" LLM_BASE_URL="http://localhost:11434/v1" LLM_MODEL="qwen2.5:7b"
```

#### 运行示例

```bash
# 命令行传入任务
python examples/simple_agent.py "读取 README.md 并总结项目"

# 交互式输入
python examples/simple_agent.py
```

#### 运行测试

```bash
# 全部测试
pytest tests/ -v

# 只跑某个模块
pytest tests/unit/test_security.py -v
pytest tests/integration/ -v

# 覆盖率报告
pytest tests/ --cov=mini_harness --cov-report=html
```

### 使用 MiniHarness 库

除了运行示例，还可以在自己的代码中导入 MiniHarness 模块：

```python
from mini_harness.tools.builtin import BashTool, FileReadTool, FileWriteTool
from mini_harness.tools.registry import ToolRegistry
from mini_harness.models.provider import (
    ModelConfig, ModelProviderType, create_provider, ProviderMessage
)

# 1. 注册工具
registry = ToolRegistry()
registry.register(BashTool())
registry.register(FileReadTool())
registry.register(FileWriteTool())

# 2. 创建 LLM Provider
config = ModelConfig(
    provider=ModelProviderType.OPENAI,
    model_id="deepseek-flash",
    api_key="<LLM_API_KEY>",
    base_url="https://api.deepseek.com",
)
provider = create_provider(config)

# 3. 调用 LLM（带工具）
tools = registry.list_tools()
response = provider.complete_with_tools(
    messages=[ProviderMessage("user", "用 bash 显示当前目录")],
    tools=tools,
)
print(response.content)
print(response.tool_calls)
```

**使用熔断器做故障转移**

```python
from mini_harness.models.provider import ModelConfig, ModelProviderType, ModelSelectionEngine, ProviderMessage

primary = ModelConfig(ModelProviderType.OPENAI, "deepseek-flash", api_key="<LLM_API_KEY>",
                      base_url="https://api.deepseek.com")
fallback = ModelConfig(ModelProviderType.OPENAI, "qwen2.5:7b", api_key="ollama",
                       base_url="http://localhost:11434/v1")

engine = ModelSelectionEngine(primary, fallback_chain=[fallback])
provider = engine.select_model()  # 按顺序选择熔断器未打开的模型

try:
    response = provider.complete([ProviderMessage("user", "Hello")])
    engine.mark_success(provider.config.model_id)
except Exception:
    engine.mark_failure(provider.config.model_id)
    # 连续失败 3 次后熔断,此后 select_model() 返回 fallback
```

### 架构总览图

下图概括 MiniHarness 各层的关系：

```mermaid
graph TD
    A["<b>用户应用层</b>"] --> B["<b>MiniHarness 框架</b>"]

    B --> C["<b>运行时引擎</b><br/>RuntimeEngine<br/>- 智能体循环管理<br/>- 工具调用执行<br/>- 运行时事件流"]

    C --> D["<b>模型</b><br/>Claude / OpenAI 兼容服务"]
    C --> E["<b>工具层</b><br/>Tools"]
    C --> F["<b>记忆层</b><br/>Memory"]

    B --> G["<b>基础保障</b>"]

    G --> G1["<b>安全防护</b><br/>security/<br/>权限/路径/护栏"]
    G --> G2["<b>可观测性</b><br/>reliability/<br/>追踪/指标/日志"]
    G --> G3["<b>评估</b><br/>tests/<br/>单元/集成"]
    G --> G4["<b>编排</b><br/>orchestration/<br/>工作流/多智能体"]

    B --> H["<b>外部环境</b><br/>文件系统、模型 API、MCP 服务器"]

    style A fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
    style B fill:#fff3e0,stroke:#ffb74d,stroke-width:2px
    style C fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    style G fill:#e8f5e9,stroke:#388e3c,stroke-width:2px
    style H fill:#fce4ec,stroke:#c2185b,stroke-width:2px
```

### 文件到章节的映射

| 文件 | 对应章节 | 关键概念 |
|-----|---------|--------|
| application.py | 4、9、11、12 | 组合各模块的应用入口 |
| core/message.py | 2 | 消息类型定义 |
| core/tool.py | 2 | Tool 基类定义 |
| core/agent.py | 2 | Agent 定义 |
| core/event.py | 2 | 事件系统 |
| runtime/engine.py | 4 | 执行流程和循环 |
| runtime/models.py | 4 | 运行时消息、内容块与状态的数据结构 |
| runtime/events.py | 4 | 运行时事件 |
| runtime/checkpoint.py | 11 | 工具调用检查点 |
| tools/registry.py | 5 | 工具注册和管理 |
| tools/builtin.py | 5 | 内置工具实现（BashTool、FileReadTool、FileWriteTool、ExecutionPipeline） |
| memory/storage.py | 6 | 记忆存储 |
| memory/context.py | 6 | 上下文管理 |
| memory/consolidation.py | 6 | 记忆整合 |
| models/provider.py | 7 | 模型提供者 |
| models/parser.py | 7 | 输出解析 |
| models/quality.py | 7 | 质量评估 |
| orchestration/engine.py | 8 | 编排引擎 |
| orchestration/planner.py | 8.1 | 模型生成任务图的规划、校验与重规划 |
| mcp/client.py | 9 | MCP 客户端生命周期 |
| mcp/transports.py | 9 | stdio 与 Streamable HTTP 传输 |
| mcp/auth.py | 9 | Bearer Token 认证 |
| mcp/integration.py | 9 | 工具发现、Schema 缓存与格式适配 |
| utils/config.py | 10 | 生产化加固 |
| reliability/tracing.py | 11 | 链路追踪 |
| reliability/monitoring.py | 11 | 指标收集 |
| reliability/logging.py | 11 | 日志系统 |
| reliability/redaction.py | 11 | 日志与追踪的敏感信息脱敏 |
| reliability/resilience.py | 11 | 重试与熔断 |
| security/permissions.py | 12.2 | 权限系统 |
| security/path_validator.py | 12.4 | 路径校验 |
| security/guardrails.py | 12.3、12.5 | 危险命令检测 |
| security/secure_executor.py | 12.5 | 安全执行器 |
| tests/ | 13 | 测试框架 |

### 扩展和集成点

#### 添加新工具

示例如下：

```python
# 在 tools/ 目录创建 new_tool.py
from mini_harness.core.tool import Tool
from mini_harness.core.tool import ToolResult

class MyCustomTool(Tool):
    def name(self) -> str:
        return "my_tool"

    def description(self) -> str:
        return "描述"

    def input_schema(self) -> dict:
        return {
            "type": "object",
            "properties": {"text": {"type": "string"}},
            "required": ["text"],
        }

    async def call(self, params: dict) -> ToolResult:
        # 实现逻辑
        return ToolResult(success=True, content=params["text"], execution_time=0.0)

# 通过工具注册表注册
from mini_harness.tools.registry import ToolRegistry
registry = ToolRegistry()
registry.register(MyCustomTool())
```

#### 自定义测试

代码如下：

```python
# 在 tests/ 目录创建 test_custom.py
from mini_harness.runtime import RuntimeEngine
from mini_harness.tools.registry import ToolRegistry
import pytest

@pytest.mark.asyncio
async def test_my_feature():
    registry = ToolRegistry()
    engine = RuntimeEngine(tool_registry=registry)
    # 自定义测试逻辑
    async for event in engine.run("test input"):
        pass
```

#### 集成新的大语言模型

示例如下：

```python
# 在 models/ 目录创建 new_llm_provider.py
from mini_harness.models.provider import BaseProvider, ModelConfig, ModelProviderType, ProviderResponse
from typing import List, Dict, Optional, Generator

class MyLLMProvider(BaseProvider):
    def complete(self, messages: List, tools: Optional[List[Dict]] = None) -> ProviderResponse:
        # 调用新的LLM
        return ProviderResponse(content="Response", tokens_used=0, model="custom-llm")

    def stream(self, messages: List, tools: Optional[List[Dict]] = None) -> Generator[str, None, None]:
        yield "Streamed response"

    def complete_with_tools(self, messages: List, tools: List[Dict]) -> ProviderResponse:
        return self.complete(messages, tools=tools)
```

### 性能基准

仓库没有提供性能数据。延迟与吞吐取决于硬件、工具和模型服务，应在自己的环境中测量，写法见 13.5.5 节。

---

**仓库地址**：https://github.com/yeasy/harness_engineering_guide

**获取最新版本**：参见本书各章节的 MiniHarness 实战部分

**问题反馈**：欢迎在 GitHub Issues 中反馈 bug 和建议
