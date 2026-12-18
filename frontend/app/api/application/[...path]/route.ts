import { NextRequest } from "next/server";

type Context = {params: Promise<{path: string[]}>};
const token = "[0-9a-fA-F-]{36}";
const root = new RegExp(`^workspaces(?:/${token}(?:/(?:predict/(?:ai4i|hydraulic|anomaly)|explanations(?:/(?:compatibility|global|${token}))?|recommendations(?:/(?:from-evidence|from-diagnostic/${token}|notifications/(?:inbox|${token}/read)|${token}(?:/(?:review|work-order))?))?|maintenance-members|fleet(?:/summary)?|assets(?:/${token}(?:/(?:sensors(?:/${token}/thresholds)?|telemetry|snapshots|overview|diagnostics))?)?|alerts(?:/intelligence|/${token}/(?:acknowledge|events|investigation))?|work-orders(?:/${token}(?:/activity)?)?|jobs(?:/${token}/cancel)?|history/(?:predictions|inspections|models)|members|runs))?)?$`);
const auth = /^auth\/(?:me|register|login|logout|change-password)$/;

async function forward(request: NextRequest, {params}: Context) {
  const path = (await params).path.join("/");
  if (!(auth.test(path) || root.test(path))) return new Response(null, {status:404});
  const origin = request.headers.get("origin");
  const host = request.headers.get("host");
  const expectedOrigin = process.env.SEALGUARD_WEB_ORIGIN ??
    (host ? request.nextUrl.protocol + "//" + host : request.nextUrl.origin);
  if (request.method !== "GET" && (origin !== expectedOrigin ||
    request.headers.get("sec-fetch-site") === "cross-site")) {
    return new Response(null, {status:403});
  }
  try {
    const chunks: Uint8Array[] = [];
    let length = 0;
    if (request.method !== "GET" && request.body) {
      const reader = request.body.getReader();
      while (true) {
        const {value, done} = await reader.read();
        if (done) break;
        length += value.byteLength;
        if (length > 8192) {
          await reader.cancel();
          return new Response(null, {status:413});
        }
        chunks.push(value);
      }
    }
    const payload = new Uint8Array(length);
    let offset = 0;
    for (const chunk of chunks) {
      payload.set(chunk, offset);
      offset += chunk.byteLength;
    }
    const url = new URL("/api/v1/" + path, process.env.SEALGUARD_API_URL ?? "http://127.0.0.1:8000");
    url.search = request.nextUrl.search;
    const cookie = request.cookies.get("sealguard_session")?.value;
    const headers: Record<string,string> = {};
    if (cookie && /^[A-Za-z0-9_-]{43}$/.test(cookie)) headers.Cookie = "sealguard_session=" + cookie;
    if (length) headers["Content-Type"] = "application/json";
    const upstream = await fetch(url, {method:request.method, headers, body:length ? payload : undefined,
      cache:"no-store", redirect:"error", signal:AbortSignal.timeout(15000)});
    const out = new Headers({"Cache-Control":"no-store","Content-Type":"application/json"});
    for (const name of ["set-cookie","retry-after","x-request-id"]) {
      const value = upstream.headers.get(name);
      if (value) out.set(name,value);
    }
    return new Response(upstream.body,{status:upstream.status,headers:out});
  } catch {
    return Response.json({message:"Application backend unavailable."},{status:503});
  }
}

export const GET = forward;
export const POST = forward;
export const PATCH = forward;
