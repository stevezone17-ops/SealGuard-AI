# database performance

The initial PostgreSQL query design indexes scoped sensor history and uses bounded history windows. Multi-row import transactions amortize commit cost. Sustained PostgreSQL throughput and partition design remain workload-dependent.
