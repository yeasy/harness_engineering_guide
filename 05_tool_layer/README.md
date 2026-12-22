# 第五章：工具层设计

## 章引言

工具(Tools)是智能体查询和改变外部系统的手段。智能体循环决定何时行动，工具层决定可以采取哪些行动，以及如何拦截越权、超时和无效的调用。

## 工具层的三个核心问题

1. **工具抽象**：如何定义一个统一的工具接口，使得各种异构的外部能力（Bash、文件系统、网络请求、数据库、API）都能被智能体调用？

2. **工具执行**：如何安全地执行工具调用，处理超时、权限、错误，并向智能体反馈结果？

3. **工具发现**：如何让智能体知道存在哪些工具、如何使用？在静态工具列表和动态工具发现之间如何平衡？

## 两个参考系统的工具哲学

### Claude Code 的设计

- **内置工具与扩展工具**：[内置工具](https://code.claude.com/docs/en/tools-reference)覆盖文件、命令、网页、子智能体和任务管理，另可通过 MCP 扩展
- **Tool<Input,Output,Progress> 泛型接口**：类型安全，支持进度报告
- **buildTool() 工厂函数**：统一构造工具
- **shouldDefer 延迟加载**：工具定义推迟到模型需要时才载入上下文
- **FileStateCache 缓存**：缓存文件状态
- **并发执行**：[只读工具可以并发，修改状态的工具依次执行](https://code.claude.com/docs/en/agent-sdk/agent-loop#parallel-tool-execution)

### OpenClaw 的设计

- **Tools + Skills 双层架构**：
  - **Tools**：底层能力（Bash、文件、搜索）
  - **Skills**：以 Markdown 编写的操作说明，告诉智能体何时、如何使用工具
- **7 级技能加载优先级**：工作区技能最高，附加目录与插件技能最低，详见 5.4.3
- **工具策略**：按允许和拒绝规则分层过滤工具
- **并发执行**：工具默认可以并发，声明 [`executionMode: "sequential"`](https://docs.openclaw.ai/plugins/tool-plugins) 的工具逐个执行

## 本章结构

- 5.1：工具抽象接口设计
- 5.2：工具执行流水线
- 5.3：工具类型体系
- 5.4：动态发现与加载
- 5.5：实战——MiniHarness 工具层
- 本章小结

## 学习要点

学完本章，读者应能理解：

1. 如何定义工具的统一接口，支持异步、进度报告、权限检查
2. 工具执行流水线的六个阶段：发现 → 权限检查 → 输入验证 → 执行 → 结果处理 → 记录
3. 不同工具类型的实现特点和权衡
4. 动态工具发现的必要性和实现方式
5. 如何在 Python 中实现一个可扩展的工具系统

## 工具与技能的关系

技能告诉智能体怎样完成一类任务，实际操作仍由工具执行：

```mermaid
%%{init: {"theme": "base", "themeVariables": {"fontSize": "14px", "primaryColor": "#FFFFFF", "primaryBorderColor": "#A8A8A8", "primaryTextColor": "#161616", "lineColor": "#8D8D8D", "edgeLabelBackground": "#FFFFFF", "clusterBkg": "#F7F8FA", "clusterBorder": "#DDE1E6", "titleColor": "#525252"}, "flowchart": {"curve": "basis", "nodeSpacing": 36, "rankSpacing": 46, "padding": 14, "wrappingWidth": 200}}}%%
flowchart TB
    accTitle: 技能与工具的关系
    accDescr: 智能体接收用户指令，读取技能中关于怎样组合工具的说明，然后调用工具。工具通过统一接口操作 bash、文件系统和网络等底层系统，并把结果返回给智能体。
    U("`**用户指令**`")
    S("`**技能 Skills**
    SKILL.md，怎样组合工具`")
    A("`**智能体**
    决定下一步行动`")
    T("`**工具 Tools**
    统一接口，单一职责`")
    B("`**底层系统**
    bash、文件系统、网络`")
    U -->|"提出任务"| A
    S -->|"提供做法"| A
    A -->|"调用"| T
    T -->|"返回结果"| A
    T -->|"操作"| B
```

## 设计决策速查

| 决策点 | Claude Code | OpenClaw | MiniHarness |
|--------|-------------|---------|------------|
| 工具接口 | Tool<I,O,P> | 带参数 Schema 的工具对象 | 异步抽象基类 |
| 执行模式 | 只读并发，写入串行 | 默认并发，可声明串行 | 顺序（可扩展） |
| 权限管理 | 权限规则与工具自检 | 工具策略 | check_permissions() 钩子 |
| 发现机制 | 内置工具与 MCP，支持延迟加载 | 内置工具与插件，技能按 7 级优先级加载 | 注册表 |
