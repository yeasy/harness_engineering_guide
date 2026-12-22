## Appendix D: MiniHarness Hands-On Project

MiniHarness, the companion project for this book, implements a small agent harness in Python. The source code is in the `lab/` directory.

### Project Overview

The project covers tool calls, memory, orchestration, MCP, observability, security (permissions, path validation, and guardrails), and testing, so you can follow the implementation alongside each chapter. It is teaching code: it does not implement the sandbox from Section 12.2.3 and is not ready for production use as is.

### How It Works

`examples/simple_agent.py` implements a working agent in about 380 lines of code and illustrates the core harness loop:

```mermaid
flowchart TD
    A["User input"] --> B["LLM inference (streaming response)"]
    B -->|"Returns text"| C["Output to user"]
    B -->|"Returns tool_call"| D["HarnessApplication<br/>Permissions / Retries / Checkpoints"]
    D --> E["Tool execution<br/>Local or MCP"]
    E -->|"Return tool results"| B

    style A fill:#e8f5e9,stroke:#388e3c
    style B fill:#e3f2fd,stroke:#1565c0
    style C fill:#f3e5f5,stroke:#7b1fa2
    style D fill:#fff3e0,stroke:#ffb74d
```

The following table maps the key components to MiniHarness modules and book chapters:

| Example Code | MiniHarness Module | Book Chapter |
|-------------|-----------------|---------|
| `LLMClient` | `models/provider.py` → `OpenAIProvider` | Chapter 7 |
| `ToolRegistry` + `FileReadTool` | `tools/registry.py` + `tools/builtin.py` | Chapter 5 |
| `HarnessApplication` | `application.py` | Integration boundary for Chapters 4, 9, 11, and 12 |
| Tool call checkpoints | `runtime/checkpoint.py` | Chapter 11 |
| `SimpleAgent.run()` loop | `runtime/engine.py` → `RuntimeEngine` | Chapter 4 |
| Streaming event output | `runtime/events.py` | Chapter 4 |

### Directory Structure

The complete MiniHarness directory structure is shown below:

```mermaid
graph TD
    A["harness_engineering_guide/"]

    A --> B["lab/"]

    B --> B1["<b>pyproject.toml</b><br/>Project configuration"]
    B --> B2["<b>README.md</b><br/>Project documentation"]

    B --> B3["<b>mini_harness/</b><br/>Main package"]

    B3 --> B3a["__init__.py"]
    B3 --> B3b["application.py"]

    B3 --> C1["<b>core/</b><br/>Core modules (Chapter 2)"]
    C1 --> C1a["__init__.py"]
    C1 --> C1b["message.py"]
    C1 --> C1c["tool.py"]
    C1 --> C1d["agent.py"]
    C1 --> C1e["event.py"]

    B3 --> C2["<b>runtime/</b><br/>Runtime modules (Chapter 4)"]
    C2 --> C2a["__init__.py"]
    C2 --> C2b["engine.py"]
    C2 --> C2c["models.py"]
    C2 --> C2d["events.py"]
    C2 --> C2e["checkpoint.py"]

    B3 --> C3["<b>tools/</b><br/>Tool layer (Chapter 5)"]
    C3 --> C3a["__init__.py"]
    C3 --> C3b["registry.py"]
    C3 --> C3c["builtin.py"]

    B3 --> C4["<b>memory/</b><br/>Memory layer (Chapter 6)"]
    C4 --> C4a["__init__.py"]
    C4 --> C4b["storage.py"]
    C4 --> C4c["context.py"]
    C4 --> C4d["consolidation.py"]

    B3 --> C5["<b>models/</b><br/>Model layer (Chapter 7)"]
    C5 --> C5a["__init__.py"]
    C5 --> C5b["provider.py"]
    C5 --> C5c["parser.py"]
    C5 --> C5d["quality.py"]

    B3 --> C6["<b>orchestration/</b><br/>Orchestration layer (Chapter 8)"]
    C6 --> C6a["__init__.py"]
    C6 --> C6b["engine.py"]
    C6 --> C6c["planner.py"]

    B3 --> C7["<b>mcp/</b><br/>MCP integration (Chapter 9)"]
    C7 --> C7a["__init__.py"]
    C7 --> C7b["client.py"]
    C7 --> C7c["transports.py"]
    C7 --> C7d["auth.py"]
    C7 --> C7e["integration.py"]

    B3 --> C8["<b>reliability/</b><br/>Observability and reliability (Chapter 11)"]
    C8 --> C8a["__init__.py"]
    C8 --> C8b["tracing.py"]
    C8 --> C8c["monitoring.py"]
    C8 --> C8d["logging.py"]
    C8 --> C8e["resilience.py"]
    C8 --> C8f["redaction.py"]

    B3 --> C9["<b>security/</b><br/>Security controls (Chapter 12)"]
    C9 --> C9a["__init__.py"]
    C9 --> C9b["permissions.py"]
    C9 --> C9c["path_validator.py"]
    C9 --> C9d["guardrails.py"]
    C9 --> C9e["secure_executor.py"]

    B3 --> C10["<b>utils/</b><br/>Utility functions (Chapter 10)"]
    C10 --> C10a["__init__.py"]
    C10 --> C10b["config.py"]

    B --> D["<b>examples/</b><br/>Usage examples"]
    D --> D1["simple_agent.py"]
    D --> D2["streamable_http_transport.py"]

    B --> E["<b>tests/</b><br/>Test suite (Chapter 13)"]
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
    E --> E4["fakes/<br/>Test doubles"]
    E4 --> E4a["mcp_server.py"]
    E4 --> E4b["mcp_clients.py"]

    style A fill:#e3f2fd
    style B3 fill:#fff3e0
    style E fill:#f3e5f5
    style D fill:#c8e6c9
```

### Core Module Code Index

#### 0. Application Composition Root

`mini_harness/application.py`

**Key class**: `HarnessApplication`

**Main methods**:

- `prepare_context()` assembles the memory context. Events record only its length, omitting the content.
- `execute_tool()` applies the same permissions, guardrails, retries, events, and checkpoints to local and MCP tools.
- `list_tools()` supplies local tool schemas to the model adapter layer.

#### 1. Messages and Events

`mini_harness/core/message.py`, `mini_harness/core/event.py`

**Key classes**: `Message`, `Event`

**Main methods**:

- `Message.to_dict()` and `Message.from_dict()` serialize and restore messages.
- `Event.to_dict()` serializes events. `EventType` lists the event types.

**Related chapter**: Chapter 2

#### 2. Tool Base Class and Agent Definition

`mini_harness/core/tool.py`, `mini_harness/core/agent.py`

**Key classes**: `Tool`, `ToolResult`, `Agent`, `AgentState`

**Main methods**:

- `Tool.call()` executes the tool and is implemented by subclasses.
- `Tool.input_schema()` returns the JSON Schema for the parameters.
- `Tool.check_permissions()` runs the tool's own permission check.

**Related chapter**: Chapter 2

#### 3. Runtime Engine

`mini_harness/runtime/engine.py`, `mini_harness/runtime/checkpoint.py`

**Key classes**: `RuntimeEngine`, `JSONCheckpointStore`

**Main methods**:

- `run()` runs the main agent loop and yields a stream of runtime events.
- `_infer()` simulates model inference.
- `_execute_tool()` executes a tool call and converts the result to a `ToolResultBlock`.
- `JSONCheckpointStore.claim()` and `complete()` register a tool call and atomically write its state and replayable result.

**Related chapter**: Chapter 4. See Chapter 11 for checkpoints.

#### 4. Tool Registry

`mini_harness/tools/registry.py`

**Key class**: `ToolRegistry`

**Main methods**:

- `register()` registers a tool.
- `get()` retrieves a tool.
- `list_tools()` lists all tools.

**Related chapter**: Chapter 5

#### 5. Built-In Tools

`mini_harness/tools/builtin.py`

**Key classes**: `BashTool`, `FileReadTool`, `FileWriteTool`, `ExecutionPipeline`

**Main methods**:

- `call()` executes each tool.
- `ExecutionPipeline.execute()` runs tool calls through the pipeline.

**Related chapter**: Chapter 5

#### 6. Memory Storage

`mini_harness/memory/storage.py`, `mini_harness/memory/context.py`, `mini_harness/memory/consolidation.py`

**Key classes**: `MemoryStore`, `MemoryEntry`, `ContextAssembler`, `ConsolidationEngine`

**Main methods**:

- `MemoryStore.save()`, `load()`, and `search_by_tag()` save, read, and search long-term memory.
- `ContextAssembler.assemble()` assembles context for a query.
- `ConsolidationEngine.consolidate()` consolidates memories.

**Related chapter**: Chapter 6

#### 7. Model Providers

`mini_harness/models/provider.py`, `mini_harness/models/parser.py`, `mini_harness/models/quality.py`

**Key classes**: `BaseProvider`, `OpenAIProvider`, `ClaudeProvider`, `ResponseParser`, `QualityGate`

**Main methods**:

- `complete()`, `stream()`, and `complete_with_tools()` form the interface shared by all providers.
- `ResponseParser.parse_response()` parses model output.
- `QualityGate.validate_tool_call()` validates tool calls.

**Related chapter**: Chapter 7

#### 8. Orchestration Engine

`mini_harness/orchestration/engine.py`, `mini_harness/orchestration/planner.py`

**Key classes**: `OrchestrationEngine`, `LLMPlanner`, `PlanValidator`

**Main methods**:

- `OrchestrationEngine.execute_workflow()` executes a workflow.
- `LLMPlanner.plan()` and `replan()` have the model generate a task graph and replan after a failure (Section 8.1.5).
- `PlanValidator.validate()` validates the task graph.

**Related chapter**: Chapter 8

#### 9. MCP Integration

`mini_harness/mcp/client.py`, `mini_harness/mcp/transports.py`, `mini_harness/mcp/auth.py`, `mini_harness/mcp/integration.py`

**Key classes**: `MCPClient`, `MCPToolRegistry`, `MCPToolAdapter`, `MiniHarnessWithMCP`

**Main methods**:

- `MCPClient.initialize()`, `call_tool()`, and `close()` manage stdio and Streamable HTTP connections through the official SDK.
- `MCPToolRegistry.discover_tools()` discovers tools and caches their schemas.
- `MCPToolAdapter.get_available_tools()` converts tools to the format LLMs use.

**Related chapter**: Chapter 9

#### 10. Production Hardening

`mini_harness/utils/config.py`

**Key class**: `Config`

**Main methods**:

- `Config.get_instance()` reads environment variables and `.env` and returns the configuration singleton.

**Related chapter**: Chapter 10

#### 11. Observability and Reliability

`mini_harness/reliability/tracing.py`, `mini_harness/reliability/monitoring.py`, `mini_harness/reliability/logging.py`, `mini_harness/reliability/resilience.py`, `mini_harness/reliability/redaction.py`

**Key classes**: `Span`, `TraceCollector`, `MonitoringSystem`, `StructuredLogger`, `RetryDecorator`, `CircuitBreaker`

**Main methods**:

- `trace_span()` and `TraceCollector.get_trace_tree()` record and display call traces.
- `MonitoringSystem.record_execution()` and `check_health()` collect metrics and check system health.
- `StructuredLogger.log_tool_call()` logs tool calls.
- `CircuitBreaker.call()` calls a function through the circuit breaker.
- `sanitize_observability_value()` redacts log and trace data.

**Related chapter**: Chapter 11

#### 12. Permission System

`mini_harness/security/permissions.py`

**Key classes**:

- `PermissionDecisionEngine` handles permission decisions.
- `PermissionPolicy` defines tool permission policies.

**Main methods**:

- `decide()` returns a permission decision (ALLOW/DENY/ASK_USER).
- `record_approval()` records user approval.
- `get_audit_logs()` retrieves audit records of permission decisions.

**Related chapter**: Section 12.5.1 excerpts this file. Section 12.2 is a separate, more complete example.

#### 13. Path Validation

`mini_harness/security/path_validator.py`

**Key class**: `PathValidator`

**Main methods**:

- `validate()` performs five layers of path validation.
  - Layer 1: Length check (inline in `validate()`, rejects paths longer than 4096 characters)
  - `_decode_all_encodings()`: Layer 2 — URL decoding
  - `_normalize_unicode()`: Layer 3 — Unicode normalization
  - `_normalize_path()`: Layer 4 — Path normalization (`posixpath.normpath` removes `..` and redundant separators)
  - `_resolve_and_check_boundaries()`: Layer 5 — realpath resolution and boundary checks

**Related chapter**: Section 12.5.2 excerpts this file. Section 12.4 is a separate example that also rejects compatibility characters and encodings that do not converge.

#### 14. Guardrail Framework

`mini_harness/security/guardrails.py`, `mini_harness/security/secure_executor.py`

**Key classes**:

- `DangerousCommandDetector` detects dangerous commands.
- `SecureToolExecutor` chains permission decisions, command guardrails, path validation, and user approval.

**Main methods**:

- `detect()` detects dangerous commands.
- `get_reason()` returns the reason a command was flagged as dangerous.
- `SecureToolExecutor.execute()` executes a tool call after the checks pass.

**Related chapter**: Sections 12.5.3 and 12.5.4. Section 12.3 is a separate example with stricter rules.

#### 15. Evaluation System

`lab/tests/`

**Test layers**:

- `unit/` contains unit tests, including security tests.
- `integration/` contains integration tests.
- The repository has no separate end-to-end or performance tests.

**Related chapter**: Chapter 13

### Quick Start

#### Installation and Configuration

```bash
# Clone the repository
git clone https://github.com/yeasy/harness_engineering_guide.git
cd harness_engineering_guide/lab

# Create a virtual environment and install the package
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -e ".[dev]"
```

MiniHarness works with any LLM service that supports the OpenAI API format. Copy `.env.example` and configure the service:

```bash
cp .env.example .env

# Supported services (choose one)
# OpenAI or another compatible service. simple_agent.py sends max_tokens, so the model must support it.
read -rsp "LLM_API_KEY: " LLM_API_KEY; echo; export LLM_API_KEY
export LLM_BASE_URL="<BASE_URL>" LLM_MODEL="<MODEL_ID>"
# DeepSeek
export LLM_API_KEY="<LLM_API_KEY>" LLM_BASE_URL="https://api.deepseek.com" LLM_MODEL="deepseek-flash"
# Local Ollama model (no paid API key required)
export LLM_API_KEY="ollama" LLM_BASE_URL="http://localhost:11434/v1" LLM_MODEL="qwen2.5:7b"
```

#### Running the Example

```bash
# Pass a task on the command line
python examples/simple_agent.py "Read README.md and summarize the project"

# Enter a task interactively
python examples/simple_agent.py
```

#### Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run tests for a specific module or directory
pytest tests/unit/test_security.py -v
pytest tests/integration/ -v

# Generate a coverage report
pytest tests/ --cov=mini_harness --cov-report=html
```

### Using the MiniHarness Library

You can also import MiniHarness modules into your own code:

```python
from mini_harness.tools.builtin import BashTool, FileReadTool, FileWriteTool
from mini_harness.tools.registry import ToolRegistry
from mini_harness.models.provider import (
    ModelConfig, ModelProviderType, create_provider, ProviderMessage
)

# 1. Register tools
registry = ToolRegistry()
registry.register(BashTool())
registry.register(FileReadTool())
registry.register(FileWriteTool())

# 2. Create an LLM provider
config = ModelConfig(
    provider=ModelProviderType.OPENAI,
    model_id="deepseek-flash",
    api_key="<LLM_API_KEY>",
    base_url="https://api.deepseek.com",
)
provider = create_provider(config)

# 3. Call the LLM with tools
tools = registry.list_tools()
response = provider.complete_with_tools(
    messages=[ProviderMessage("user", "Use bash to print the current directory")],
    tools=tools,
)
print(response.content)
print(response.tool_calls)
```

**Using a Circuit Breaker for Failover**

```python
from mini_harness.models.provider import ModelConfig, ModelProviderType, ModelSelectionEngine, ProviderMessage

primary = ModelConfig(ModelProviderType.OPENAI, "deepseek-flash", api_key="<LLM_API_KEY>",
                      base_url="https://api.deepseek.com")
fallback = ModelConfig(ModelProviderType.OPENAI, "qwen2.5:7b", api_key="ollama",
                       base_url="http://localhost:11434/v1")

engine = ModelSelectionEngine(primary, fallback_chain=[fallback])
provider = engine.select_model()  # Pick the first model whose circuit breaker is not open

try:
    response = provider.complete([ProviderMessage("user", "Hello")])
    engine.mark_success(provider.config.model_id)
except Exception:
    engine.mark_failure(provider.config.model_id)
    # After 3 consecutive failures the breaker opens, and select_model() returns the fallback
```

### Architecture Overview

The diagram below shows how the layers of MiniHarness fit together:

```mermaid
graph TD
    A["<b>User application layer</b>"] --> B["<b>MiniHarness framework</b>"]

    B --> C["<b>Runtime engine</b><br/>RuntimeEngine<br/>- Agent loop management<br/>- Tool call execution<br/>- Runtime event stream"]

    C --> D["<b>Model</b><br/>Claude / OpenAI-compatible services"]
    C --> E["<b>Tool layer</b><br/>Tools"]
    C --> F["<b>Memory layer</b><br/>Memory"]

    B --> G["<b>Supporting services</b>"]

    G --> G1["<b>Security controls</b><br/>security/<br/>Permissions/Paths/Guardrails"]
    G --> G2["<b>Observability</b><br/>reliability/<br/>Traces/Metrics/Logs"]
    G --> G3["<b>Evaluation</b><br/>tests/<br/>Unit/Integration"]
    G --> G4["<b>Orchestration</b><br/>orchestration/<br/>Workflows/Multi-agent coordination"]

    B --> H["<b>External environment</b><br/>File system, model APIs, MCP servers"]

    style A fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
    style B fill:#fff3e0,stroke:#ffb74d,stroke-width:2px
    style C fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    style G fill:#e8f5e9,stroke:#388e3c,stroke-width:2px
    style H fill:#fce4ec,stroke:#c2185b,stroke-width:2px
```

### File-to-Chapter Mapping

| File | Chapter or Section | Key Concepts |
|-----|---------|--------|
| application.py | 4, 9, 11, 12 | Application entry point that composes the modules |
| core/message.py | 2 | Message type definitions |
| core/tool.py | 2 | Tool base class definition |
| core/agent.py | 2 | Agent definition |
| core/event.py | 2 | Event system |
| runtime/engine.py | 4 | Execution flow and loops |
| runtime/models.py | 4 | Data structures for runtime messages, content blocks, and state |
| runtime/events.py | 4 | Runtime events |
| runtime/checkpoint.py | 11 | Tool call checkpoints |
| tools/registry.py | 5 | Tool registration and management |
| tools/builtin.py | 5 | Built-in tool implementations (BashTool, FileReadTool, FileWriteTool, ExecutionPipeline) |
| memory/storage.py | 6 | Memory storage |
| memory/context.py | 6 | Context management |
| memory/consolidation.py | 6 | Memory consolidation |
| models/provider.py | 7 | Model providers |
| models/parser.py | 7 | Output parsing |
| models/quality.py | 7 | Quality evaluation |
| orchestration/engine.py | 8 | Orchestration engine |
| orchestration/planner.py | 8.1 | Planning, validation, and replanning with model-generated task graphs |
| mcp/client.py | 9 | MCP client lifecycle |
| mcp/transports.py | 9 | stdio and Streamable HTTP transports |
| mcp/auth.py | 9 | Bearer token authentication |
| mcp/integration.py | 9 | Tool discovery, schema caching, and format conversion |
| utils/config.py | 10 | Production hardening |
| reliability/tracing.py | 11 | Distributed tracing |
| reliability/monitoring.py | 11 | Metrics collection |
| reliability/logging.py | 11 | Logging system |
| reliability/redaction.py | 11 | Redaction of sensitive data in logs and traces |
| reliability/resilience.py | 11 | Retries and circuit breaking |
| security/permissions.py | 12.2 | Permission system |
| security/path_validator.py | 12.4 | Path validation |
| security/guardrails.py | 12.3, 12.5 | Dangerous command detection |
| security/secure_executor.py | 12.5 | Secure executor |
| tests/ | 13 | Testing framework |

### Extension and Integration Points

#### Adding a New Tool

The following example shows how to add a tool:

```python
# Create new_tool.py in the tools/ directory
from mini_harness.core.tool import Tool
from mini_harness.core.tool import ToolResult

class MyCustomTool(Tool):
    def name(self) -> str:
        return "my_tool"

    def description(self) -> str:
        return "Description"

    def input_schema(self) -> dict:
        return {
            "type": "object",
            "properties": {"text": {"type": "string"}},
            "required": ["text"],
        }

    async def call(self, params: dict) -> ToolResult:
        # Implement the tool logic
        return ToolResult(success=True, content=params["text"], execution_time=0.0)

# Register the tool with the tool registry
from mini_harness.tools.registry import ToolRegistry
registry = ToolRegistry()
registry.register(MyCustomTool())
```

#### Writing Custom Tests

The following code defines a custom test:

```python
# Create test_custom.py in the tests/ directory
from mini_harness.runtime import RuntimeEngine
from mini_harness.tools.registry import ToolRegistry
import pytest

@pytest.mark.asyncio
async def test_my_feature():
    registry = ToolRegistry()
    engine = RuntimeEngine(tool_registry=registry)
    # Add custom test logic
    async for event in engine.run("test input"):
        pass
```

#### Integrating a New Large Language Model

The following example shows how to implement a provider:

```python
# Create new_llm_provider.py in the models/ directory
from mini_harness.models.provider import BaseProvider, ModelConfig, ModelProviderType, ProviderResponse
from typing import List, Dict, Optional, Generator

class MyLLMProvider(BaseProvider):
    def complete(self, messages: List, tools: Optional[List[Dict]] = None) -> ProviderResponse:
        # Call the new LLM
        return ProviderResponse(content="Response", tokens_used=0, model="custom-llm")

    def stream(self, messages: List, tools: Optional[List[Dict]] = None) -> Generator[str, None, None]:
        yield "Streamed response"

    def complete_with_tools(self, messages: List, tools: List[Dict]) -> ProviderResponse:
        return self.complete(messages, tools=tools)
```

### Performance Benchmarks

The repository provides no performance figures. Latency and throughput depend on the hardware, tools, and model service, so measure them in your own environment as described in Section 13.5.5.

---

**Repository**: https://github.com/yeasy/harness_engineering_guide

**Latest version**: See the hands-on MiniHarness sections in each chapter.

**Feedback**: Report bugs and share suggestions through GitHub Issues.
