## Chapter Summary

**Prompts, plugins, model calls, and feature switches keep changing in production, so every change needs limits, checks, and a way back.**

- **System prompts (10.1)**: Put stable content before the cache boundary and task context after it. Trim by priority when the budget is tight, and raise an error if required sections do not fit.
- **Plugin system (10.2)**: A plugin packages skills, hooks, and commands, and a skill call is denied without approval. A plugin in the host process has no real isolation.
- **Performance and cost (10.3)**: Result cache keys must include the user or tenant, and costs are reserved before each request. Judge model routing by cost per successful task, not by token price alone.
- **Configuration and feature gates (10.4)**: Values come from environment variables, then project configuration, then global configuration. Rollout assignment stays consistent across processes, and a stage rolls back when its error rate exceeds the threshold.
- **MiniHarness in production (10.5)**: Layered configuration, manifest-driven plugin loading, prompt templates, and a multi-turn execution loop extend the existing repository code.

Confirm each item before release:

- [ ] Credentials come only from environment variables or a secret manager, never from configuration files or logs
- [ ] A fingerprint tracks the static prompt prefix, so the cause of a falling hit rate can be found
- [ ] Per-request, per-task, and daily costs have limits that are checked before each request
- [ ] New features start with a small rollout, and rollback conditions are defined and rehearsed
- [ ] Tool and model calls have timeouts and concurrency limits

The next chapter covers observability, feedback, and recovery when failures occur.
