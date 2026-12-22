## 本章小结

Harness 层安全假定模型可能出错或被误导，由权限、护栏、路径校验和沙箱共同限制工具调用的后果。

- **威胁模型（12.1）**：按影响与可能性评分，恶意工具调用和路径穿越优先级最高。间接提示注入的入口遍布网页、邮件和其他智能体的消息，写入长期记忆后还会影响后续会话。
- **权限（12.2）**：先判断决策权归属，再按风险决定人工介入的程度。未登记的工具默认拒绝，批准只对相同参数有效，子智能体不能获得超出父级的权限。
- **沙箱（12.2.3）**：`setrlimit` 只限制资源用量，不能隔离文件和网络；容器与宿主机共用内核；虚拟机隔离最强，开销也最大。
- **护栏（12.3）**：先解析命令结构，再检查每一段实际执行的命令，无法判断的语法一律拒绝。黑名单会漏掉 `find -delete` 和脚本文件，需要可靠边界时应改用命令白名单和沙箱。
- **路径校验（12.4）**：先规范化，再用 `realpath` 解析并检查边界，执行时使用校验后的路径。校验不能识别硬链接；目录可能被并发修改时，应把校验与打开合为一步。
- **MiniHarness 实现（12.5）**：`SecureToolExecutor` 依次执行权限决策、命令护栏、路径校验和用户批准。命令与路径检查只对固定名称的工具生效，新接入的 MCP 工具须另行校验。

上线前至少确认以下几项：

- [ ] 所有工具调用都经过权限决策，未登记的工具默认拒绝
- [ ] 所有路径参数都经过校验，包括 MCP 工具的参数
- [ ] 命令在容器或更强的隔离环境中执行，并设有超时
- [ ] 审计日志记录每次允许、拒绝及其原因，敏感信息已脱敏
- [ ] 已用本章列出的绕过方式测试护栏和路径校验

### 扩展阅读

- OWASP Top 10 for Agentic Applications 2026: https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/
- OWASP Top 10 for LLM Applications 2026: https://genai.owasp.org/top-10-for-llm-applications-2026/
- OWASP Path Traversal: https://community.owasp.org/attacks/Path_Traversal
- Linux Capabilities: https://man7.org/linux/man-pages/man7/capabilities.7.html
- AppArmor Security Profiles: https://gitlab.com/apparmor/apparmor/-/wikis/home
- Kubernetes Security: https://kubernetes.io/docs/concepts/security/
- NIST AI Risk Management Framework: https://www.nist.gov/itl/ai-risk-management-framework

下一章讨论评估与质量保障，说明如何验证智能体的行为是否符合预期。
