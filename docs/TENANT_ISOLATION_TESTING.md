# tenant isolation testing

The PostgreSQL integration test exercises two independent sessions, hidden workspace existence, token binding and single use, and viewer write denial. The schema test separately verifies a rejected cross-workspace foreign key.
