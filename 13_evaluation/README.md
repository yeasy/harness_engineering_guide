# 第十三章：评估与质量保障

工具调用通过了安全检查，任务仍可能因工具选错、参数有误或规划不当而失败。智能体进入生产环境，除安全防护外还需要 **可量化的质量标准**。

本章从三个层级定量评估智能体系统：

- 步骤级：单个工具调用是否正确
- 轨迹级：工具调用序列是否高效
- 任务级：最终是否完成用户目标

## 核心主题

1. **评估方法论**：如何分别评估单个步骤、执行轨迹和最终结果
2. **端到端测试**：如何在真实场景中测试智能体系统
3. **基准测试**：如何使用学术基准(GAIA、WebArena、SWE-Bench)
4. **持续评估**：生产环境中的质量监控
5. **实战测试**：为 MiniHarness 建立完整测试套件

## 行业现状

LangChain 的 [State of Agent Engineering](https://www.langchain.com/state-of-agent-engineering) 调查显示，87% 的团队已开展评估，但只有 12% 非常有信心及时发现生产中的质量回退。NIST 于 2026 年 2 月 17 日宣布 [AI Agent Standards Initiative](https://www.nist.gov/news-events/news/2026/02/announcing-ai-agent-standards-initiative-interoperable-and-secure)，推动智能体互操作、安全和身份方面的标准制定。

## 本章的实用价值

- 快速上手：直接跳到 13.2，学习端到端测试框架
- 建立基线：13.3 介绍如何在自有系统上复现学术基准
- 持续改进：13.4 介绍如何监控线上质量并接入可观测性工具

## 本章结构

- 13.1：Harness 评估方法论
- 13.2：端到端测试策略
- 13.3：基准测试
- 13.4：持续评估与监控
- 13.5：实战：MiniHarness 完整测试

---

下一章展望 Harness 工程的未来方向。
