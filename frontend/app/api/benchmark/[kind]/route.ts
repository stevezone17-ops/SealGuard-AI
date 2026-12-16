const kinds = new Set(["ai4i", "hydraulic", "anomaly"]);

export async function POST(request: Request, { params }: { params: Promise<{ kind: string }> }) {
  const { kind } = await params;
  if (!kinds.has(kind)) return Response.json({ message: "Unknown prediction." }, { status: 404 });
  try {
    const body = await request.text();
    if (body.length > 4096) return Response.json({ message: "Request too large." }, { status: 413 });
    const base = process.env.SEALGUARD_API_URL ?? "http://127.0.0.1:8000";
    const response = await fetch(new URL("/api/v1/predictions/" + kind, base), {
      method: "POST", headers: { "Content-Type": "application/json" },
      body, cache: "no-store", signal: AbortSignal.timeout(60000), redirect: "error",
    });
    return Response.json(await response.json(), { status: response.status });
  } catch {
    return Response.json({ message: "Prediction service unavailable." }, { status: 503 });
  }
}
