import type { Config, Context } from "@netlify/functions";
import { getStore } from "@netlify/blobs";

// Follow-up tracking for "News on your companies" on the Sales Dashboard's Companies tab: which stories someone on the
// team has already commented on or congratulated. One record: { "<story url>": { by, at } }.
// GET  /api/sales-news -> { ok, done }
// POST /api/sales-news { url, done: true | false } -> { ok, done }
// The edge gate has already checked the site password.

const json = (o: unknown, status = 200) =>
  new Response(JSON.stringify(o), { status, headers: { "content-type": "application/json", "cache-control": "no-store" } });

export default async (req: Request, context: Context) => {
  const store = getStore({ name: "sales-news", consistency: "strong" });
  try {
    const done: Record<string, any> = (await store.get("done", { type: "json" })) || {};
    if (req.method === "GET") return json({ ok: true, done });
    if (req.method === "POST") {
      const b: any = await req.json();
      const url = String(b.url || "");
      if (!/^https:\/\/\S{5,600}$/.test(url)) return json({ ok: false, error: "bad request" }, 400);
      if (b.done) done[url] = { by: decodeURIComponent(context.cookies.get("bmd_user") || "") || "someone", at: new Date().toISOString() };
      else delete done[url];
      await store.setJSON("done", done);
      return json({ ok: true, done });
    }
    return json({ ok: false, error: "method not allowed" }, 405);
  } catch (err) {
    return json({ ok: false, error: "storage unavailable" }, 502);
  }
};

export const config: Config = { path: "/api/sales-news", method: ["GET", "POST"] };
