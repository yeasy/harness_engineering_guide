## Appendix C: Recommended Resources

This appendix lists key resources and references for learning and practicing harness engineering. See Appendix B for research papers and technical specifications.

### Official Framework Documentation

#### Anthropic / Claude

**Official Claude API Documentation**

- https://platform.claude.com/docs/en/home
- Latest model information, API reference, and best practices
- Recommendation: Essential reading, 5 stars

**Model Context Protocol (MCP)**

- https://modelcontextprotocol.io/specification/latest
- MCP specification, reference implementations, and tool development guides (initiated by Anthropic and hosted by the Linux Foundation)
- Recommendation: Essential reading, 5 stars

**Claude Code Examples**

- https://github.com/anthropics/anthropic-sdk-python
- Official Python SDK and complete examples
- Recommendation: Reference, 5 stars

#### Open-Source Frameworks

**Official LangChain Tutorials**

- https://docs.langchain.com/oss/python/langchain/overview
- Agents, chained reasoning, tool integration, and more
- Recommendation: For in-depth use, 4 stars

**LlamaIndex Documentation**

- https://developers.llamaindex.ai/python/framework/
- RAG, data connectors, and agent integration
- Recommendation: Essential reading for data management, 4 stars

**AutoGen / Microsoft Agent Framework**

- https://microsoft.github.io/autogen/
- Multi-agent conversations and collaboration frameworks (Microsoft has combined AutoGen and Semantic Kernel into Microsoft Agent Framework)
- Recommendation: Reference for multi-agent projects, 3 stars

### Open-Source Projects and Tools

#### Agent Frameworks

**OpenClaw**

- https://github.com/openclaw/openclaw
- An autonomous agent framework created by Peter Steinberger (formerly Clawdbot). Supports Heartbeat mode and behavioral constraints defined in SOUL.md.
- Recommendation: Architecture reference, 5 stars

**Claude Code**

- https://github.com/anthropics/claude-code
- Anthropic’s official agentic coding tool includes a complete harness implementation covering permissions, security, and evaluation. The repository is public, but Anthropic’s commercial terms govern its use. It should not be described as open source.
- Recommendation: Essential reading, 5 stars

**AgentLego**

- https://github.com/InternLM/agentlego
- A tool integration framework that supports combining multimodal tools
- Recommendation: Reference, 3 stars

#### Observability and Monitoring

**Langfuse**

- https://github.com/langfuse/langfuse
- An open-source observability platform for LLM applications that supports agent trajectory tracing
- Recommendation: Essential for production, 5 stars

**LangSmith**

- LangChain’s official product for debugging, evaluating, and monitoring agents
- Recommendation: First choice for LangChain users, 4 stars

**OpenTelemetry**

- https://opentelemetry.io
- An open-source observability standard for application performance monitoring
- Recommendation: For standardized deployments, 3 stars

**Prometheus**

- https://prometheus.io
- An open-source time-series database for metrics collection and alerting
- Recommendation: For large-scale systems, 4 stars

#### Security Tools

**OWASP GenAI Security Project**

- https://genai.owasp.org/
- Security risks and safeguards for AI systems, including separate Top 10 lists for LLM applications and agentic applications
- Recommendation: Essential reading for security assessments, 5 stars

**Bandit**

- https://github.com/PyCQA/bandit
- A static analysis tool that detects unsafe patterns in Python code
- Recommendation: For CI/CD integration, 4 stars

### Learning Resources

#### Online Courses

**Anthropic Academy**

- https://anthropic.skilljar.com/
- Anthropic’s official platform for free AI engineering courses. Launched in March 2026, it offers 13+ self-paced courses.
- Recommendation: Essential coursework, 5 stars

**LangChain Academy**

- https://academy.langchain.com
- LangChain’s official learning platform offers self-paced courses on LangGraph, agent engineering, and related topics.
- Recommendation: For getting started quickly, 4 stars

**Fast.ai - Practical Deep Learning**

- https://course.fast.ai
- Focuses on deep learning and also covers topics relevant to agents
- Recommendation: Supplementary background, 3 stars

#### Books

**Anthropic Official Documentation & Cookbook**

- https://platform.claude.com/docs/en/home and https://github.com/anthropics/claude-cookbooks
- Anthropic’s official documentation and collection of practical examples, both updated regularly
- Recommendation: Essential reading, 5 stars

**LangChain Official Documentation**

- https://docs.langchain.com/oss/python/langchain/overview
- Detailed documentation and tutorials for the LangChain framework
- Recommendation: Essential reading for LangChain users, 4 stars

**Designing Machine Learning Systems**

- Chip Huyen
- Machine learning system design principles that also apply to agent systems
- Recommendation: For developing system design skills, 4 stars

#### Blogs and Articles

**Anthropic Blog**

- https://www.anthropic.com/research
- Latest research and technical insights
- Recommendation: Essential reading. Updated every two weeks.

**LangChain Blog**

- https://www.langchain.com/blog
- Agent engineering case studies and best practices
- Recommendation: Essential reading. Updated weekly.

**Towards AI on Medium**

- https://pub.towardsai.net
- Community articles and discussions on agent engineering
- Recommendation: Reference. Updated daily.

**AI Engineering in Practice** (in Chinese)

- Practical experience shared by practitioners in China
- Recommendation: Reference for local practices. Updated irregularly.

### Tools and Platforms

#### Development Tools

**VS Code with Python Extensions**

- https://code.visualstudio.com
- Standard development environment
- Recommendation: 5 stars

**Jupyter Notebook / JupyterLab**

- https://jupyter.org
- Exploration and prototyping
- Recommendation: 4 stars

**Git & GitHub**

- https://github.com
- Version control and collaboration
- Recommendation: Essential skills, 5 stars

#### API Testing Tools

**Postman**

- https://postman.com
- REST API testing
- Recommendation: For API debugging, 3 stars

**Python httpx**

- An asynchronous HTTP client
- Recommended for command-line testing

#### Testing Frameworks

**pytest**

- https://docs.pytest.org/en/stable/
- A standard Python testing framework
- Recommendation: Essential to learn, 5 stars

**pytest-asyncio**

- Support for asynchronous testing
- Recommendation: Essential for agent systems, 5 stars

**Hypothesis**

- https://hypothesis.works
- Property-based testing
- Recommendation: For advanced testing, 4 stars

### Security Resources

**NIST AI Safety Institute (AISI) / CAISI**

- https://www.nist.gov/caisi
- AI safety research and standardization (renamed the Center for AI Standards and Innovation in 2025)
- Recommendation: Essential reading for tracking standards development, 5 stars

**CWE - Common Weakness Enumeration**

- https://cwe.mitre.org
- A classification of common coding weaknesses
- Recommendation: Reference for security audits, 4 stars

**SonarQube**

- https://www.sonarsource.com/products/sonarqube/
- Code quality and security scanning
- Recommendation: For enterprise use, 4 stars

**Trivy**

- https://github.com/aquasecurity/trivy
- Vulnerability scanning for containers and dependencies
- Recommendation: Essential for container deployments, 4 stars

### Communities and Discussions

#### Discord Communities

**Anthropic Developer Community**

- https://discord.gg/anthropic
- Official developer community
- Recommendation: For the latest information, 5 stars

**LangChain Community**

- https://discord.gg/6adMQxSpJS
- LangChain users and developers
- Recommendation: For troubleshooting help, 4 stars

**OpenAI Community**

- https://community.openai.com
- Cross-platform discussions about agents
- Recommendation: For reference and comparison, 3 stars

#### GitHub Discussions

**Model Context Protocol Issues**

- https://github.com/modelcontextprotocol/modelcontextprotocol/issues
- Official MCP issue tracker and discussion forum
- Recommendation: For tracking issues and proposals, 4 stars

**LangChain Discussions**

- https://github.com/langchain-ai/langchain/discussions
- Community discussions and knowledge sharing
- Recommendation: Reference for best practices, 4 stars

#### Conferences and In-Person Events

**AI Engineering Forum** (China)

- Held at irregular intervals
- Recommendation: For connecting with local practitioners, 4 stars

**Code with Claude** (Anthropic developer event)

- Anthropic’s official developer conference
- Recommendation: For the latest developments, 5 stars

**NeurIPS / ICML / ICLR** (academic conferences)

- Held annually
- Recommendation: For the latest research, 4 stars

### Suggested Learning Path

#### Month 1: Build a Foundation

**Weeks 1–2**

- Read Chapters 1–4 of this book.
- Learn the basics of the Claude API.
- Complete the hello-world agent example.

**Weeks 3–4**

- Implement basic tool calls.
- Learn the fundamentals of MCP.
- Get familiar with basic security safeguards.

**Recommended Resources**

- Claude API documentation
- LangChain quickstart
- Chapters 1–4 of this book

#### Month 2: Build Practical Skills

**Weeks 5–6**

- Build a multistep agent.
- Learn about debugging and observability.
- Integrate Langfuse for monitoring.

**Weeks 7–8**

- Implement security safeguards (Chapter 12).
- Establish an evaluation baseline (Chapter 13).
- Get started with performance optimization.

**Recommended Resources**

- Complete LangChain documentation
- Chapters 5–13 of this book
- Langfuse user guide

#### Month 3: Explore Advanced Topics

**Weeks 9–10**

- Prototype a multi-agent system.
- Explore standardization and interoperability.
- Track revisions to the MCP specification. (The protocol uses date-based version numbers such as `2025-11-25` and `2026-07-28`. It has no semantic versions such as “2.0.” Language-specific SDKs use semantic versioning. For example, the Python `mcp` package has reached `2.0.0`. Protocol revisions and SDK version numbers are independent. Keep them distinct.)

**Weeks 11–12**

- Read research papers on agents (GAIA, WebArena, and others).
- Participate in community discussions.
- Plan what to pursue next.

**Recommended Resources**

- Agent research papers and benchmarks
- Chapter 14 of this book
- NIST standards documentation
- Community discussions and case studies

### Recommended Resources by Role

#### Software Engineers

**Essential Reading**

- Official Claude API documentation
- MCP specification
- Chapters 1–8 and 12–13 of this book

**Recommended Reading**

- LangChain documentation
- GAIA and WebArena papers
- Source code for open-source frameworks

**Recommended Tools**

- VS Code + Python
- Jupyter for exploration
- Langfuse for monitoring

#### Technical Leads

**Essential Reading**

- This entire book
- NIST AI safety documentation
- LangChain’s State of Agent Engineering report

**Recommended Reading**

- Key research papers (GAIA, SWE-Bench, and others)
- Comparative analyses of frameworks
- Cost-benefit analyses

**Recommended Activities**

- NIST standards working groups
- MCP community discussions
- Industry forums

#### Security and Compliance Professionals

**Essential Reading**

- Chapter 12 of this book
- OWASP AI Security
- NIST standards documentation

**Recommended Reading**

- CWE classifications
- Threat modeling case studies
- Security audit guides

**Recommended Tools**

- Bandit
- SonarQube
- Trivy

#### Product Managers

**Essential Reading**

- Overviews of Chapters 1 and 9–14 of this book
- GAIA/WebArena benchmarks
- Case studies of agent applications

**Recommended Reading**

- LangChain State of Agent Engineering
- Gartner Magic Quadrant
- Competitive analyses

**Recommended Activities**

- Industry forums and conferences
- Standards discussions

### Suggested Reading Paths

#### Beginners

- Read the GAIA and WebArena papers (Appendix B) to learn about agent benchmarks.
- Read the Claude API documentation to master the basics.
- Follow the LangChain quickstart to begin developing agents.

#### Intermediate Readers

- Study the ReAct paper to understand its reasoning framework.
- Explore the MCP specification and implementations in depth.
- Study security safeguards (OWASP, ToolEmu, and others).

#### Experts

- Follow developments in the NIST AI Agent Standards Initiative.
- Study multi-agent systems and emergent behavior.
- Explore operating system architectures for agents.

---

**Resource Update Schedule**: This list is updated quarterly to reflect the latest tools, resources, and community developments.

**Feedback**: Please submit feedback if you have a resource to recommend or find an error.

## May 2026 Snapshot (as_of: 2026-05-18)

The following table lists official announcements from April and May 2026 directly related to harness engineering. Consult the official documentation for definitive technical details.

| Item | Organization | Status | as_of | Official Link / Affected Sections |
|------|--------|------|-------|----------------------|
| Anthropic Managed Agents | Anthropic | Public beta (beta header `managed-agents-2026-04-01`), standard token rates + $0.08/session-hour | 2026-04-09 | platform.claude.com/docs/en/managed-agents/overview, affects §10.5 and §14.1 |
| Anthropic Cowork GA | Anthropic | GA | 2026-04-09 | anthropic.com/news, affects §14.2 |
| Anthropic Dreaming | Anthropic | New Managed Agents feature (offline memory consolidation) | 2026-05-06 | anthropic.com/news, affects §6.1 / §14.3 |
| claude-agent-sdk rename | Anthropic | Renamed from `claude-code-sdk` for use in the harness/agent application layer | 2026 | pypi.org/project/claude-agent-sdk, affects Appendix C and §4.5 |
| Claude Code Plugins + Marketplace | Anthropic | Public beta launched with `.claude-plugin/marketplace.json` and the `/plugin` command | 2025-10 | code.claude.com/docs, affects §10.2 |
