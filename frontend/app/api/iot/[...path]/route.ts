type Context = { params: Promise<{path: string[]}> };
const reads = /^(?:stream|status|simulation|alerts|assets\/hydraulic-\d{3}(?:\/telemetry)?)$/;
const writes = /^(?:simulation|alerts\/[a-f0-9]{32}\/acknowledge)$/;

async function forward(request: Request, {params}: Context) {
  const path = (await params).path.join("/");
  const write = request.method === "POST";
  if (!(write ? writes : reads).test(path)) return new Response(null, {status: 404});
  try {
    let body: string | undefined;
    if (write && request.body) {
      const reader = request.body.getReader();
      const decoder = new TextDecoder();
      let bytes = 0;
      body = "";
      while (true) {
        const {value, done} = await reader.read();
        if (done) break;
        bytes += value.byteLength;
        if (bytes > 4096) {
          await reader.cancel();
          return new Response(null, {status: 413});
        }
        body += decoder.decode(value, {stream:true});
      }
      body += decoder.decode();
    }
    const base = process.env.SEALGUARD_API_URL ?? "http://127.0.0.1:8000";
    const target = new URL("/api/v1/iot/" + path, base);
    target.search = new URL(request.url).search;
    const upstream = await fetch(target, {
      body, method: request.method, cache: "no-store", redirect: "error",
      headers: write ? {"Content-Type":"application/json"} : {},
      signal: AbortSignal.any([request.signal, AbortSignal.timeout(path === "stream" ? 65000 : 5000)]),
    });
    return new Response(upstream.body, {status: upstream.status, headers: {
      "Content-Type": upstream.headers.get("Content-Type") ?? "application/json",
      "Cache-Control": "no-store",
    }});
  } catch {
    return Response.json({message:"Telemetry API unavailable"}, {status:503});
  }
}
export const GET = forward;
export const POST = forward;
