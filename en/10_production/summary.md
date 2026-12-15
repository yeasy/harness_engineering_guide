## Chapter Summary

### Core Concepts

#### 10.1 System Prompt Engineering

**Modular architecture**:

- Core Identity (cacheable, 2 KB)
- Capabilities (cacheable, 20 KB)
- Domain Knowledge (cacheable, 25 KB)
- Context-Specific (not cacheable, 7 KB)

**Key metrics**:

- Total size: Set according to the model’s context window and product constraints
- Cache boundaries: Set according to the provider’s caching capabilities and the cache hit rate
- Cache savings: Read rates vary by model. The initial write incurs a separate charge
- Divide the prompt into modules to maximize the cache hit rate

#### 10.2 Plugins and Extensions

**Four extension types**:

1. Plugin: A complete functional module
2. Skill: A single capability (a set of tools)
3. Hook: A callback for system events
4. Command: A user-facing command

**Key concepts**:

- Plugins should be fully independent
- Hooks should be synchronous and fast
- Version compatibility must be declared explicitly
- Plugin marketplace management and version control

#### 10.3 Performance Optimization

**Three dimensions**:

1. **Token efficiency**: Caching, compression, and shorter prompts
2. **Latency reduction**: Concurrency, streaming, and cache warming
3. **Cost control**: Switching to less expensive models, batching, and monitoring metrics

**Key optimizations**:

- Reuse complete tool definitions at the application layer to reduce the overhead of repeated discovery and construction
- Cache system prompts (read rates on cache hits vary by model, and cost estimates must include cache writes)
- Run tool calls concurrently (a 3× improvement in latency)
- Stream large responses

#### 10.4 Configuration and Feature Gating

**Configuration layers**:

1. Compile time: Dead code elimination with Bun feature()
2. Environment level: .env files and environment variables
3. Runtime: GrowthBook feature gates
4. User level: Personal settings and preferences

**Staged rollouts**:

- Percentage-based cohorts (1%, 10%, 100%)
- User groups (specific agents or departments)
- Schedules (planned releases)
- Automatic rollback conditions

#### 10.5 Preparing MiniHarness for Production

The complete production-grade MiniHarness implementation includes:

- Modular system prompts
- A configuration management system
- A simple plugin loading mechanism
- Runtime feature gates

### How This Chapter Fits into the Overall Architecture

Chapter 10 connects functional architecture with reliability architecture:

```mermaid
flowchart TD
    A["<b>Chapters 8–9: Functional Architecture</b><br/>What the system does"] --> B["<b>Chapter 10: Production Architecture</b><br/>How it does so efficiently"]
    B --> C["<b>Chapter 11: Reliability Architecture</b><br/>How it keeps running when failures occur"]

    style A fill:#e3f2fd
    style B fill:#fff9c4,stroke:#ffb74d,stroke-width:2px
    style C fill:#e8f5e9
```

### Production Readiness Checklist

#### System Prompts

- [ ] Prompts are organized into modules
- [ ] As much content as possible is static to facilitate caching
- [ ] Dynamic content is kept to a minimum
- [ ] Token usage is reviewed regularly

#### Configuration Management

- [ ] There are at least three environments (dev, staging, prod)
- [ ] Sensitive information is supplied through environment variables
- [ ] Configuration changes require no redeployment
- [ ] Configuration is under version control, and changes are audited

#### Performance Metrics

- [ ] Monitor average latency (target <2 seconds)
- [ ] Monitor token usage (target <50% of baseline)
- [ ] Monitor error rate (target <1%)
- [ ] Monitor costs (per-token billing)

#### Feature Releases

- [ ] Test new features with 1% of users first
- [ ] Monitor specific success metrics
- [ ] Define automatic rollback conditions
- [ ] Record relevant information in logs for investigation

### Connections to Other Chapters

- ← Chapter 9 provides MCP tool support
- → Chapter 11 uses the configuration introduced here to control fault tolerance policies

### Future Extensions

#### Short Term

1. Implement full configuration hot reloading
2. Add more runtime metrics
3. Support rollback to earlier configuration versions

#### Long Term

1. A distributed configuration service (Consul/etcd)
2. An automated feature recommendation system
3. Automated prompt optimization and tuning
4. Cost forecasts and optimization recommendations

### Chapter Recap

Modular prompts, layered configuration, and feature gates help teams maintain a production harness and release changes without downtime.

- A modular prompt architecture makes full use of caching
- Flexible configuration supports deployment across multiple environments
- Feature gates enable safe, gradual rollouts
- The plugin system supports extensions
- Performance monitoring guides optimization

These practices help teams keep the harness reliable while maintaining code quality and releasing updates quickly.
