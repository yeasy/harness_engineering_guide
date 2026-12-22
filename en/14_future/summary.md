## Chapter Summary

This chapter examined where harness engineering is heading from three angles: agent-native applications, standardization, and open problems.

### Key Points

- **Agent-native applications**: Operating system responsibilities such as processes, memory, drivers, communication, and permissions all have counterparts in agent systems, but no unified interface exists yet. A long-running autonomous agent needs task state in external storage, leases, and limits on repeated attempts.
- **Standardization**: MCP already makes tools interoperable. Permission policies, hooks, memory formats, and orchestration logic still depend on the framework. The NIST initiative is still gathering input and conducting research, and it has not published a compliance standard. Keep protocol details inside an adapter layer.
- **Open problems**: Errors accumulate over longer task sequences, and checking and correcting along the way helps more than simply extending the reasoning. Long-term memory, emergent behavior, verifiable tool results, and cost trade-offs still lack general solutions.
- **Timely simplification**: Components added to make up for model limitations should undergo ablation testing as models improve. Permissions, sandboxes, audits, and confirmation before irreversible actions are not candidates for removal.

### Where to Invest

The following recommendations reflect this book’s judgment. Adjust them to the risks and benefits of your business.

| Stage | Invest In | Hold Off On |
|------|------|------|
| Now | Security controls (Chapter 12), an evaluation baseline (Chapter 13), an MCP adapter layer | Building your own agent operating system, multi-agent architectures without a clear benefit |
| Medium term | Migration to new MCP versions, agent identity and delegated authorization, tool reuse across frameworks | Deep customization based on unfinished standards |
| Long term | Following research on reliability theory, long-term memory, and formal verification | Running critical business on research prototypes |

### Suggested Learning Path

| Step | Read | Practice |
|------|------|------|
| 1 | Chapters 1–4: basic architecture and runtime | Run the MiniHarness example and trace one complete tool call |
| 2 | Chapters 5–9: tools, memory, models, orchestration, and MCP | Implement and register your own tool, and connect an MCP server |
| 3 | Chapter 12: security | Connect the permission engine and test it with bypass cases |
| 4 | Chapter 13: evaluation | Build an evaluation baseline with confidence intervals |
| 5 | Chapters 10–11: production optimization and reliability | Rehearse timeouts, crash recovery, and failed compensations |

See Appendices B and C for papers, official documentation, and community resources.

### Closing Thoughts

This book approached one question from four angles: architecture, optimization, security, and evaluation.

> **How can AI systems extend human capabilities reliably, safely, and effectively?**

Models, protocols, and frameworks will keep changing. The engineering requirements are more stable: behavior can be observed, permissions have boundaries, results can be verified, and failures can be recovered from.
