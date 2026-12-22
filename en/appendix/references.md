## Appendix B: References

This appendix lists the main academic papers, technical specifications, and industry reports cited in the book, organized by topic. Other sources are linked directly in the text. See Appendix C for open-source tools and learning resources.

### Academic Papers and Research

#### Agent Benchmarks and Evaluation

1. **GAIA: A Benchmark for General AI Assistants**

   - Mialon, Fourrier, et al. (Meta, Hugging Face, and others), 2023
   - https://arxiv.org/abs/2311.12983 | [archive.org](https://web.archive.org/web/*/arxiv.org/abs/2311.12983)
   - 466 questions across three difficulty levels that evaluate agents’ reasoning and tool use

2. **WebArena: A Realistic Web Environment for Building Autonomous Agents**

   - Zhou et al. (CMU), 2023
   - https://arxiv.org/abs/2307.13854
   - 812 realistic website automation tasks across four domains: e-commerce, social forums, collaborative software development, and content management

3. **SWE-bench: Can Language Models Resolve Real-World GitHub Issues?**

   - Jimenez et al. (Princeton & UChicago), 2023 (ICLR 2024)
   - https://arxiv.org/abs/2310.06770 | [archive.org](https://web.archive.org/web/*/arxiv.org/abs/2310.06770)
   - 2,294 real GitHub issues that evaluate the ability to understand and modify code

4. **AgentBench: Evaluating LLMs as Agents**

   - Liu et al. (Tsinghua University and others), 2023
   - https://arxiv.org/abs/2308.03688
   - Multiple categories of benchmark tasks across 8 domains

5. **SkillOpt: Executive Strategy for Self-Evolving Agent Skills**

   - Yang et al. (Microsoft Research and others), 2026
   - https://arxiv.org/abs/2605.23904
   - Treats natural-language Skill documents as external, trainable state for a frozen agent. Optimizes reusable Skills through scored rollouts, controlled edits, and a validation gate based on held-out data.

6. **Agentic Harness Engineering: Observability-Driven Automatic Evolution of Coding-Agent Harnesses**

   - Lin, Liu, et al. (Fudan University, Peking University, and others), 2026-04
   - https://arxiv.org/abs/2604.25850
   - Keeps the underlying model fixed and uses observability signals to automatically refine tools, middleware, and long-term memory. Over 10 rounds of evolution, Pass@1 on Terminal-Bench 2 rose from 69.7% to 77.0%, surpassing the human-designed Codex-CLI harness (71.9%). Most gains came from tools, middleware, and long-term memory, with less contribution from the system prompt.

7. **Measuring AI Ability to Complete Long Software Tasks**

   - METR, 2025-03
   - https://arxiv.org/abs/2503.14499 and https://metr.org/time-horizons/
   - Introduces the task-completion time horizon, which measures the duration of tasks an agent can complete at a given success rate in terms of the time a human expert would need. METR reports both 50% and 80% thresholds. The time horizon for frontier models roughly doubles every seven months. See METR’s reports for specific values.

#### Prompt Engineering and Optimization

8. **Chain-of-Thought Prompting Elicits Reasoning in Large Language Models**

   - Google, 2022
   - https://arxiv.org/abs/2201.11903
   - A foundational paper showing how step-by-step reasoning improves LLM performance

9. **ReAct: Synergizing Reasoning and Acting in Language Models**

   - Google & Princeton, 2023
   - https://arxiv.org/abs/2210.03629
   - Principles of an agent framework that combines reasoning and action

#### Security and Adversarial Attacks

10. **Not What You've Signed Up For: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection**

    - Greshake, Abdelnabi, et al. (CISPA, Saarland University, and others), 2023
    - https://arxiv.org/abs/2302.12173
    - A systematic taxonomy of indirect prompt injection attacks and an analysis of their real-world impact, covering attack vectors such as data theft and worm propagation

11. **Identifying the Risks of LM Agents with an LM-Emulated Sandbox (ToolEmu)**

    - Ruan et al. (University of Toronto, Vector Institute, Stanford, and others), 2024 (ICLR 2024)
    - https://arxiv.org/abs/2309.15817
    - Uses a language model to emulate a tool execution environment and assess agent safety risks. Includes 36 high-risk tools and 144 test cases.

12. **Agent-SafetyBench: Evaluating the Safety of LLM Agents**

    - Zhang, Cui, et al., 2024
    - https://arxiv.org/abs/2412.14470
    - 349 interactive environments and 2,000 test cases covering 8 categories of safety risks and 10 common failure modes

#### Long-Term Memory and Reasoning

13. **In-Context Learning and Induction Heads**

    - Anthropic, 2022
    - https://arxiv.org/abs/2209.11895
    - How LLMs use context to learn

### Technical Documentation and Specifications

#### Official Anthropic Documentation

14. **Claude API Documentation**

    - Anthropic, 2026
    - https://platform.claude.com/docs/en/home | [archive.org](https://web.archive.org/web/*/platform.claude.com/docs/en/home)
    - API usage, limits, and best practices for Claude models

15. **Model Context Protocol (MCP) Specification**

    - Initiated by Anthropic and hosted by the Linux Foundation, 2024–2026
    - https://modelcontextprotocol.io/specification/latest and https://github.com/modelcontextprotocol/modelcontextprotocol | [archive.org](https://web.archive.org/web/*/modelcontextprotocol.io/specification/latest)
    - An open standard for defining and interacting with tools. See the official specification/latest page for the current version.

16. **Claude Code Documentation**

    - Anthropic, 2026
    - https://code.claude.com/docs/en/overview and https://code.claude.com/docs/en/permissions
    - Documentation on using and configuring Claude Code, including permission modes, permission rules, and sandboxing

#### International Standards

17. **NIST AI Agent Standards Initiative**

    - NIST CAISI (Center for AI Standards and Innovation), 2026. Now called the SI Agent Standards Initiative
    - https://www.nist.gov/super-intelligence/si-agent-standards-initiative | [archive.org](https://web.archive.org/web/*/nist.gov/artificial-intelligence/ai-agent-standards-initiative)
    - An AI agent standardization initiative launched by the U.S. National Institute of Standards and Technology. It covers interoperability, security, and other topics.

18. **IEEE Standards for Autonomous Systems**

    - IEEE, 2024
    - https://standards.ieee.org/initiatives/autonomous-intelligence-systems/standards/
    - Standards for the behavior, safety, and reliability of autonomous systems

#### Open-Source Framework Documentation

19. **LangChain Documentation**

    - LangChain, 2023–2026
    - https://docs.langchain.com/oss/python/langchain/overview
    - Agents, tools, chained reasoning, memory management, and related topics

20. **LlamaIndex (formerly GPT Index)**

    - Jerry Liu & team, 2023–2026
    - https://www.llamaindex.ai
    - Data connectivity and retrieval-augmented generation (RAG)

21. **AutoGen: Enabling Next-Gen Large Language Model Applications**

    - Microsoft, 2023
    - https://microsoft.github.io/autogen
    - Multi-agent frameworks and conversation engineering. The repository is archived, and [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) is its successor

### Industry Reports

22. **2027 State of Agent Engineering**

    - LangChain, December 2026 (survey conducted from November 3 to December 7, 2026, with 1,106 responses)
    - https://www.langchain.com/state-of-agent-engineering
    - Finds that 87% of teams run evaluations, but only 12% are very confident that they would quickly notice a quality regression in production. Security and compliance is the top blocker to production deployment.

23. **Magic Quadrant for AI Application Development Platforms**

    - Gartner, 2025 (the first Magic Quadrant for this market)
    - https://www.gartner.com/en/documents/7188230
    - Market positioning and evaluation of agent frameworks and tools

24. **Beijing Municipal Measures to Accelerate Agent-Led Development**

    - Beijing Municipal Commission of Development and Reform and other agencies, document 京发改〔2026〕1185 号, July 2026
    - https://www.beijing.gov.cn/zhengce/zhengcefagui/202607/t20260723_4781085.html
    - A policy document setting out 10 measures for developing Beijing’s agent industry. Article 2 formally introduces harness engineering and the Agent Interconnection Protocol (AIP). Article 3 names the role of forward-deployed engineer (FDE). Article 6 proposes a token economy and value-based pricing.

25. **Implementation Guidelines for the Standardized Use and Innovative Development of Agents**

    - Cyberspace Administration of China, National Development and Reform Commission, and Ministry of Industry and Information Technology (three agencies), 2026-05-08
    - https://www.cac.gov.cn/2026-05/08/c_1779979789472520.htm
    - China’s first comprehensive policy document on agents. It clarifies the appropriate boundaries and required permissions for three kinds of decisions: those reserved for users themselves, those requiring user authorization, and those agents may make independently. Users must have the right to be informed about autonomous agent decisions and retain final decision-making authority. Agents must act within the scope of user authorization.

### Engineering Blog Posts

26. **Building workflows for agents with Skills and Interpreters**

    - Hunter Lovell (LangChain), 2026-05-29
    - https://www.langchain.com/blog/interpreter-skills
    - Interpreter Skills in Deep Agents package deterministic subworkflows as importable TypeScript modules. `SKILL.md` declares when to invoke them, and an interpreter executes them inside the harness. This approach preserves both workflow determinism and agent autonomy.

27. **Harness design for long-running application development**

    - Prithvi Rajasekaran (Anthropic), 2026-03
    - https://www.anthropic.com/engineering/harness-design-long-running-apps
    - Harness design practices for long-running agent applications. Defines “context anxiety” and advocates context resets and other techniques to support long-running autonomous tasks (cited in Sections 2.2, 4.5, 8.3.4, and 14.3).

28. **Code execution with MCP: Building more efficient agents**

    - Anthropic Engineering, 2025-11-04
    - https://www.anthropic.com/engineering/code-execution-with-mcp
    - Agents write code to call MCP tools and load tool definitions on demand. Intermediate results stay in the execution environment. In the example, token usage drops from about 150,000 to about 2,000 (cited in Section 8.2.8).

29. **12-Factor Agents: Principles for building reliable LLM applications**

    - Dex Horthy (HumanLayer), 2025
    - https://github.com/humanlayer/12-factor-agents
    - Principles for production-grade LLM applications modeled on the Twelve-Factor App. They include treating tools as structured outputs, owning your control flow, and treating agents as stateless reducers (cited in Section 1.4.4).
