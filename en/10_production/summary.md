## Chapter Summary

This chapter covers how to run a harness reliably and economically in production, and how to release changes without downtime.

- **System prompts (10.1)**: Put stable content such as identity, capabilities, and domain knowledge first, and task context after the cache boundary. Trim by priority when the budget is tight, and raise an error if required sections do not fit.
- **Plugin system (10.2)**: A plugin packages skills, hooks, and commands. Every skill call passes a permission check and is denied without approval. A plugin in the host process has no real isolation.
- **Performance and cost (10.3)**: Application caches reduce repeated discovery and calls, and prefix caching reduces repeated computation. Result cache keys must include the user or tenant. Judge model routing by cost per successful task, not by token price alone.
- **Configuration and feature gates (10.4)**: Environment variables take precedence over project configuration, which takes precedence over global configuration. Rollout assignment must be consistent across processes. Track the error rate separately for each stage and roll back when it exceeds the threshold.
- **MiniHarness in production (10.5)**: Layered configuration, manifest-driven plugin loading, and prompt templates extend the repository’s existing execution loop and tool registry.

Confirm each item before release:

- [ ] Credentials come only from environment variables or a secret manager, never from configuration files or logs
- [ ] A fingerprint tracks the static prompt prefix, so the cause of a falling hit rate can be found
- [ ] Per-request, per-task, and daily costs have limits that are checked before each request
- [ ] New features start with a small rollout, and rollback conditions are defined and rehearsed
- [ ] Tool and model calls have timeouts and concurrency limits

The next chapter covers observability, feedback, and recovery when failures occur.
