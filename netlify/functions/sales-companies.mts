import type { Config, Context } from "@netlify/functions";
import { getStore } from "@netlify/blobs";

// Companies taken off the Sales Dashboard's Companies tab. One record: { "<HubSpot company id>": { n, by, at } }.
// A removed company is left out of the table, tiles and chart for everyone until someone puts it back. Nothing in
// HubSpot changes.
// GET  /api/sales-companies -> { ok, hidden }
// POST /api/sales-companies { id, name, hidden: true | false } -> { ok, hidden }
// The edge gate has already checked the site password.

const json = (o: unknown, status = 200) =>
  new Response(JSON.stringify(o), { status, headers: { "content-type": "application/json", "cache-control": "no-store" } });

export default async (req: Request, context: Context) => {
  const store = getStore({ name: "sales-companies", consistency: "strong" });
  try {
    const hidden: Record<string, any> = (await store.get("hidden", { type: "json" })) || {};
    if (req.method === "GET") return json({ ok: true, hidden });
    if (req.method === "POST") {
      const b: any = await req.json();
      const id = String(b.id || "");
      if (!/^\d{1,20}$/.test(id)) return json({ ok: false, error: "bad request" }, 400);
      if (b.hidden) hidden[id] = { n: String(b.name || "").slice(0, 120), by: decodeURIComponent(context.cookies.get("bmd_user") || "") || "someone", at: new Date().toISOString() };
      else delete hidden[id];
      await store.setJSON("hidden", hidden);
      return json({ ok: true, hidden });
    }
    return json({ ok: false, error: "method not allowed" }, 405);
  } catch (err) {
    return json({ ok: false, error: "storage unavailable" }, 502);
  }
};

export const config: Config = { path: "/api/sales-companies", method: ["GET", "POST"] };
