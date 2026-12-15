## Chapter Summary

This chapter examined the future of harness engineering.

### Three Paths Forward

Three developments are shaping how teams build harnesses.

#### Path 1: Agent-Native Applications

**From** “AI enhances existing applications” **to** “agents make up the application”

**Key developments**: Agent as operating system (Agent-as-OS), multi-agent collaboration, and persistent, self-directed agents

**Engineering implications**:

- Architecture shifts from client/server (C/S) to Agent-OS.
- Development shifts from procedural to goal-driven approaches.
- Testing shifts from unit testing to behavioral verification.

**Timeline (this book’s assessment)**: If reliability, cost efficiency, and standardization continue to improve, small-scale applications will predominate in 2026–2028. Agent-native applications may become mainstream in the 2030s.

#### Path 2: The Evolution of Standards

**From** “each framework goes its own way” **to** “a unified ecosystem”

**Key developments**: Continued evolution of MCP, NIST CAISI standards, and interoperability across frameworks

**Engineering implications**:

- Tools become reusable (write once, use across frameworks).
- Engineers can move between projects and organizations more easily (skills transfer).
- Companies can collaborate across the industry (supply chains emerge).

**Timeline**: In 2026, NIST is advancing research, workshops, and collaboration on standards. Interoperability frameworks, compliance requirements, and the pace of enterprise adoption remain subject to further official announcements and industry validation.

#### Path 3: Breakthroughs in Fundamental Research

**From** “engineering based on heuristics” **to** “theory-driven design”

**Key developments**: Reliability theory, long-term memory mechanisms, and control of emergent behavior

**Engineering implications**:

- Smarter adaptive systems
- More predictable behavior
- Greater robustness

**Timeline**: Research is underway and will continue for years.

### A Decision Guide for Engineers

#### Today

**What to do now**:

1. Deepen your knowledge of current frameworks and tools such as Claude Code and OpenClaw.
2. Implement comprehensive security controls (Chapter 12).
3. Establish an evaluation baseline (Chapter 13).
4. Track changes to the MCP specification and prepare to adapt.

**Avoid investing too early in**:

- Multi-agent systems (standards remain unsettled)
- Long-term memory systems (still under research)
- Agent-as-OS implementations (still premature)

#### Medium-Term Priorities

**Areas to explore actively**:

- Migration to new versions of MCP
- Tracking NIST’s AI Agent Standards Initiative and voluntary guidance
- Prototypes for multi-agent collaboration
- Interoperability across frameworks

**Investment priorities**:

- Standardized tool libraries to simplify future reuse
- More comprehensive evaluation frameworks to facilitate future benchmarking
- Documentation and training to help engineers move between teams and projects

#### Long-Term Outlook

**Prepare to**:

- Adopt the agent-native paradigm.
- Participate in standards development.
- Invest in people who conduct fundamental research.

### The Central Question of This Book

This book examines harness systems from four perspectives: architecture, optimization, security, and evaluation. Together, they address one fundamental question:

>**How can AI systems reliably, safely, and effectively extend human capabilities?**

The question extends beyond technology to design philosophy, ethics, and economics:

- **Design**: How should Agent-OS architecture evolve?
- **Ethics**: Where do the limits of an autonomous agent’s responsibility lie?
- **Economics**: Who bears responsibility for failures? Who benefits?
- **Society**: How will the rise of work performed by agents affect employment?

### Advice for Readers

#### For Engineers

1. Build a solid foundation. Master the principles of architecture and interaction in Chapters 1–8.
2. Develop expertise. Choose one area, such as security, performance, or evaluation, and study it in depth.
3. Keep learning. Reassess every six months whether your technology stack is still the best choice.
4. Participate in the community. Contribute to discussions about MCP and NIST standards.

#### For Engineering Managers

1. Invest in training. Agent engineering is a new field that requires systematic training.
2. Establish standards. Draw on this book’s recommendations for architecture, security, and evaluation.
3. Balance innovation and stability. Plan for the future without rushing to adopt the latest features.
4. Pay attention to talent. Skilled agent engineers will become increasingly scarce.

#### For Business Leaders

1. Recognize the value. In this book’s assessment, agent systems will become an important source of competitive advantage in 2026 and beyond.
2. Assess the risks. Security and reliability are essential.
3. Plan investments. Develop an agent strategy with a 3–5-year horizon.
4. Embrace openness. Supporting standardization and ecosystem development pays off over the long term.

### Closing Thoughts

*Harness Engineering Guide* documents the period when harness engineering first emerged as a distinct engineering discipline. This period has several defining characteristics:

- Language models are now sufficiently capable, including contemporary flagship models such as Claude Opus 5.5 / Sonnet 5.5, GPT-6, and Llama 4.
- Early harness frameworks have matured enough for reuse.
- There are enough production applications to draw practical engineering lessons.
- NIST has formally launched its AI agent standardization effort, though the standards are still under development.
- Fundamental research is still in its early stages.

Engineers, managers, researchers, and business decision-makers can all find a role at this stage and contribute to the field.

How harness engineering evolves over the next decade will depend on the choices and innovations of its practitioners.

---

### Additional Resources

#### Further Reading

- **Papers**: The original GAIA, WebArena, and SWE-Bench papers
- **Official documentation**: Anthropic SDK, Claude API, and the MCP specification
- **Open-source projects**: LangChain, LlamaIndex, and AutoGen

#### Communities

- NIST AI agent standardization working group
- MCP community forums
- Anthropic developer community
- AI engineering learning communities in China

#### Suggested Learning Path

The recommended learning path consists of the following stages:

```mermaid
graph LR
    A["<b>Stage 1</b><br/>2 weeks"] --> B["<b>Stage 2</b><br/>2 weeks"]
    B --> C["<b>Stage 3</b><br/>1 week"]
    C --> D["<b>Stage 4</b><br/>1 week"]
    D --> E["<b>Stage 5</b><br/>Optional"]

    A --> A1["<b>Read Chapters 1–4</b><br/>Master the basic architecture"]
    A --> A2["Run the MiniHarness example successfully"]
    A --> A3["Understand how tool calls work"]

    B --> B1["<b>Read Chapters 5–8</b><br/>Master advanced features"]
    B --> B2["Implement your own tools"]
    B --> B3["Evaluate LLM options"]

    C --> C1["<b>Read Chapter 12</b><br/>Security controls"]
    C --> C2["Integrate security modules"]
    C --> C3["Run security tests"]

    D --> D1["<b>Read Chapter 13</b><br/>Evaluation methods"]
    D --> D2["Establish an evaluation baseline"]
    D --> D3["Benchmark performance"]

    E --> E1["<b>Read Chapter 14</b><br/>Future outlook"]
    E --> E2["Track evolving standards"]
    E --> E3["Plan for future technologies"]

    style A fill:#fff9c4
    style B fill:#c8e6c9
    style C fill:#bbdefb
    style D fill:#f8bbd0
    style E fill:#e1bee7
```

---

Thank you for reading *Harness Engineering Guide*. We hope you use what you have learned to build the next generation of applications.
