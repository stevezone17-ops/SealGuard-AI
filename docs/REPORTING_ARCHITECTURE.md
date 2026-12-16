# Reporting architecture

History uses existing authenticated endpoints; report jobs use the actor-scoped durable queue. Refresh shows actual state. Cancellation is limited to queued jobs and refreshes after concurrent-state rejection.

See the [engineering contract](REPORTING_WORKSPACE.md) for implementation scope and limitations.
