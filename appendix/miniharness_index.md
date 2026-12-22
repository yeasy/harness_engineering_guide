## 附录 D：MiniHarness 实战项目

MiniHarness 是本书配套的实战项目，一个用 Python 实现、最小但完整的 Agent Harness 系统。源代码位于 `lab/` 目录。

### 项目概览

MiniHarness 从架构、工具调用、记忆、编排、安全、评估等方面展示 Harness 框架的核心设计原理。借助本项目，读者可以理解 Harness 系统的完整架构，学习安全防护的具体实现，掌握评估框架的搭建，并在此基础上构建生产级系统。

项目特性包括：完整的工具调用框架、多层安全防护（权限、路径校验、护栏）、评估测试体系、可观测性与日志基础设施。

### 工作原理

`examples/simple_agent.py` 实现了一个约 360 行的完整 Agent，展示了 Harness 的核心循环：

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

- `prepare_context()`：组装记忆上下文，事件只记录长度而不记录正文
- `execute_tool()`：让本地与 MCP 工具共用权限、护栏、重试、事件和检查点
- `list_tools()`：向模型适配层提供本地工具 Schema

#### 1. 消息和事件

`mini_harness/core/message.py`、`mini_harness/core/event.py`

**关键类**：`Message`、`Event`

**主要方法**：

- 消息格式定义
- 事件类型枚举

**代码位置**：第 2 章详细代码实现

#### 2. Tool 基类和智能体定义

`mini_harness/core/tool.py`、`mini_harness/core/agent.py`

**关键类**：`Tool`、`Agent`

**主要方法**：

- 工具定义接口
- Agent 状态管理

**代码位置**：第 2 章完整实现

#### 3. 运行时引擎

`mini_harness/runtime/engine.py`、`mini_harness/runtime/checkpoint.py`

**关键类**：`RuntimeEngine`

**主要方法**：

- `run()`: 主智能体循环，生成运行时事件流
- `_infer()`: 模拟模型推理
- `_execute_tool()`: 执行工具调用并转换为 `ToolResultBlock`
- `JSONCheckpointStore`: 原子写入工具调用状态和可重放结果

**代码位置**：第 4 章详细代码实现

#### 4. 工具注册表

`mini_harness/tools/registry.py`

**关键类**：`ToolRegistry`

**主要方法**：

- `register()`: 注册工具
- `get()`: 获取工具
- `list_tools()`: 列出所有工具

**代码位置**：第 5 章完整实现

#### 5. 内置工具

`mini_harness/tools/builtin.py`

**关键类**：内置工具实现

**主要方法**：

- 标准工具的完整实现

**代码位置**：第 5 章详细代码

#### 6. 记忆存储

`mini_harness/memory/storage.py`、`mini_harness/memory/context.py`、`mini_harness/memory/consolidation.py`

**关键类**：`MemoryStore`、`MemoryEntry`、`ContextAssembler`、`ConsolidationEngine`

**主要方法**：

- 长期记忆存储
- 上下文管理
- 记忆整合

**代码位置**：第 6 章完整实现

#### 7. 模型提供者

`mini_harness/models/provider.py`、`mini_harness/models/parser.py`、`mini_harness/models/quality.py`

**关键类**：`BaseProvider`、`OpenAIProvider`、`ClaudeProvider`、`ResponseParser`、`QualityGate`

**主要方法**：

- 模型调用接口
- 输出解析逻辑
- 质量评估

**代码位置**：第 7 章详细代码实现

#### 8. 编排引擎

`mini_harness/orchestration/engine.py`、`mini_harness/orchestration/planner.py`

**关键类**：`OrchestrationEngine`、`LLMPlanner`、`PlanValidator`

**主要方法**：

- 复杂工作流编排
- 多智能体协调
- 由模型生成任务图并校验、修复、重规划（8.1.5）

**代码位置**：第 8 章完整实现

#### 9. MCP 集成

`mini_harness/mcp/client.py`、`mini_harness/mcp/transports.py`、`mini_harness/mcp/auth.py`、`mini_harness/mcp/integration.py`

**关键类**：`MCPClient`、`MCPToolRegistry`、`MCPToolAdapter`、`MiniHarnessWithMCP`

**主要方法**：

- 官方 SDK 的 stdio 与 Streamable HTTP 生命周期
- Bearer Token、自定义请求头、超时取消和显式关闭
- 工具发现、Schema 缓存与 LLM 格式适配

**代码位置**：第 9 章详细代码

#### 10. 生产化加固

`mini_harness/utils/config.py`

**关键类**：`Config`

**主要方法**：

- 配置管理
- 生产参数调优

**代码位置**：第 10 章完整实现

#### 11. 可观测性和可靠性

`mini_harness/reliability/tracing.py`、`mini_harness/reliability/monitoring.py`、`mini_harness/reliability/logging.py`、`mini_harness/reliability/resilience.py`

**关键类**：`Span`、`TraceCollector`、`MonitoringSystem`、`StructuredLogger`、`RetryDecorator`、`CircuitBreaker`

**主要方法**：

- 链路追踪
- 指标收集
- 日志记录
- 可靠性保障

**代码位置**：第 11 章详细代码实现

#### 12. 权限系统

`mini_harness/security/permissions.py`

**关键类**：

- `PermissionDecisionEngine`: 权限决策核心
- `PermissionPolicy`: 工具权限策略

**主要方法**：

- `decide()`: 做出权限决策(ASK/AUTO/DENY)
- `record_approval()`: 记录用户批准
- `get_audit_logs()`: 读取权限决策审计记录

**代码位置**：第 12.2 节详细代码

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

**代码位置**：第 12.4 节给出完整的教学实现（其中长度检查与平台规范化各自拆成了独立方法 `_check_length()`、`_normalize_platform()`），第 12.5 节的精简版与本仓库代码一致

#### 14. 护栏框架

`mini_harness/security/guardrails.py`

**关键类**：

- `DangerousCommandDetector`: 危险命令检测

**主要方法**：

- `detect()`: 检测危险命令
- `get_reason()`: 返回危险命令命中的原因

**代码位置**：第 12.3 节完整实现

#### 15. 评估系统

`lab/tests/`

**关键类**：测试套件

**主要方法**：

- 单元测试
- 集成测试
- 安全测试
- 端到端和性能测试属于扩展目标，当前仓库未提供独立测试层

**代码位置**：第 13 章完整实现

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
import asyncio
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
    messages=[ProviderMessage("user", "用 bash 查看系统信息")],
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

MiniHarness 的整体架构由多个层级组成，以下是完整的系统架构关系：

```mermaid
graph TD
    A["<b>用户应用层</b>"] --> B["<b>MiniHarness 框架</b>"]

    B --> C["<b>运行时引擎</b><br/>RuntimeEngine<br/>- 智能体循环管理<br/>- 工具调用编排<br/>- 提示词构建与优化"]

    C --> D["<b>模型</b><br/>Claude"]
    C --> E["<b>工具层</b><br/>Tools"]
    C --> F["<b>数据层</b><br/>Storage"]

    B --> G["<b>基础保障</b>"]

    G --> G1["<b>安全防护</b><br/>Safety<br/>权限/路径/护栏"]
    G --> G2["<b>可观测性</b><br/>Observability<br/>追踪/指标/日志"]
    G --> G3["<b>评估</b><br/>Tests<br/>单元/集成/端到端"]
    G --> G4["<b>编排</b><br/>Orchestration<br/>工作流/多智能体"]

    B --> H["<b>基础设施层</b><br/>文件系统、数据库、外部API、容器运行时"]

    style A fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
    style B fill:#fff3e0,stroke:#ffb74d,stroke-width:2px
    style C fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    style G fill:#e8f5e9,stroke:#388e3c,stroke-width:2px
    style H fill:#fce4ec,stroke:#c2185b,stroke-width:2px
```

### 文件到章节的映射

| 文件 | 对应章节 | 关键概念 |
|-----|---------|--------|
| core/message.py | 2 | 消息类型定义 |
| core/tool.py | 2 | Tool 基类定义 |
| core/agent.py | 2 | Agent 定义 |
| core/event.py | 2 | 事件系统 |
| runtime/engine.py | 4 | 执行流程和循环 |
| runtime/models.py | 4 | 模型管理 |
| runtime/events.py | 4 | 运行时事件 |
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
| mcp/integration.py | 9 | MCP 集成 |
| utils/config.py | 10 | 生产化加固 |
| reliability/tracing.py | 11 | 链路追踪 |
| reliability/monitoring.py | 11 | 指标收集 |
| reliability/logging.py | 11 | 日志系统 |
| reliability/redaction.py | 11 | 日志与追踪的敏感信息脱敏 |
| reliability/resilience.py | 11 | 重试与熔断 |
| security/permissions.py | 12.2 | 权限系统 |
| security/path_validator.py | 12.4 | 路径校验 |
| security/guardrails.py | 12.3 | 护栏防护 |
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
