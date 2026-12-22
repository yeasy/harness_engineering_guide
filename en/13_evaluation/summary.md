## Chapter Summary

**Evaluating an agent means checking whether the result is correct, the process is sound, and the cost is acceptable, and stating how reliable those numbers are.**

- **Methodology (13.1)**: Score steps, trajectories, and tasks separately, and align a trajectory with its reference before comparing them. When optimizing a Skill, accept a change based on tasks that played no part in the edit.
- **End-to-end testing (13.2)**: Mock tests check the loop logic, and tests with real components check the final result. For regression comparisons, state the preferred direction and allowable change for each metric. A new regression test must fail on the old implementation.
- **Benchmarking (13.3)**: Keep reference answers on the scoring side and follow the official scoring rules. Report a success rate with its sample size, confidence interval, harness version, and budget, and check for flawed tasks and data contamination.
- **Continuous evaluation (13.4)**: Break production metrics down by task type, and never fill missing data with defaults. Build the anomaly baseline from normal history only. Set the A/B sample size in advance, and count crashes as failures.
- **Testing MiniHarness (13.5)**: Unit and integration tests are implemented, while E2E and performance tests remain to be added. When testing a rejection, also confirm that no side effect occurred.

The next chapter explores future directions in harness engineering.
