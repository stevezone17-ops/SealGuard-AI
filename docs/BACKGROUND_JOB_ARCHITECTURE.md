# background job architecture

One worker per process claims rows with FOR UPDATE SKIP LOCKED, using a 60-second fenced lease. Expired jobs can retry, up to three attempts. Handlers produce bounded read-only reports and exports or an in-memory synthetic experiment. Their side effects are limited to recording a result. Cancellation is available while queued. Execution may repeat after lease expiry.
