type Context = { params: Promise<{action: string}> };

async function forward(request: Request, context: Context) {
  const { action } = await context.params;
  if (!(request.method === "GET" && action === "models") &&
      !(request.method === "POST" && action === "inspect")) return new Response(null, {status: 404});
  const url = new URL("/api/v1/vision/" + action, process.env.SEALGUARD_API_URL ?? "http://127.0.0.1:8000");
  url.searchParams.set("model", new URL(request.url).searchParams.get("model") ?? "");
  try {
    const options: RequestInit & { duplex?: "half" } = {
      method: request.method, cache: "no-store", redirect: "error", signal: AbortSignal.timeout(60000),
    };
    if (request.method === "POST") {
      options.body = request.body;
      options.duplex = "half";
    }
    const response = await fetch(url, options);
    return new Response(response.body, {status: response.status, headers: {"Content-Type": "application/json"}});
  } catch {
    return Response.json({message: "Inspection service unavailable."}, {status: 503});
  }
}
export const GET = forward;
export const POST = forward;
