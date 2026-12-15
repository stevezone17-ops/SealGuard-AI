# IoT security model

Development traffic stays on loopback. Broker authentication uses local credentials kept outside Git. Remote deployments require authenticated API access, broker ACLs and TLS with certificate verification. Limit incoming message size, queue depth, live connections and historical queries. Simulation controls change synthetic state only. Historical replay carries a distinct provenance.
