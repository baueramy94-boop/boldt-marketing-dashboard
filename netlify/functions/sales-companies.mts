import type { Config, Context } from "@netlify/functions";
import { getStore } from "@netlify/blobs";

// Settings the team keeps on the Sales Dashboard's Companies tab. Nothing in HubSpot changes.
//   hidden  companies taken off the tab: { "<HubSpot company id>": { n, by, at } }. A removed company is left out of the
//           table, tiles and chart for everyone until someone puts it back.
//   status  open RFP or proposal: { "<HubSpot company id>": { s: "rfp" | "proposal", by, at } }. A company with a status
//           always shows on the tab, even with no recent activity (hs-accounts.mts reads the same record).
// GET  /api/sales-companies -> { ok, hidden, status }
// POST /api/sales-companies { id, name, hidden: true | false }            -> { ok, hidden, status }
// POST /api/sales-companies { id, status: "rfp" | "proposal" | "" }       -> { ok, hidden, status }
// The edge gate has already checked the site password.

// Starting statuses Amy gave on Dec 15, 2026, by HubSpot company id. Anything saved on the tab replaces these.
// Keep this list in step with the copy in hs-accounts.mts.
const SEED: Record<string, string> = { "15571541797": "rfp", "8827783200": "rfp", "917187127": "proposal", "40788658193": "proposal" };
const SEED_AT = "2026-12-15T18:00:00.000Z";

const json = (o: unknown, status = 200) =>
  new Response(JSON.stringify(o), { status, headers: { "content-type": "application/json", "cache-control": "no-store" } });
const merged = (saved: Record<string, any>) => {
  const out: Record<string, any> = {};
  Object.entries(SEED).forEach(([id, s]) => (out[id] = { s, by: "Amy", at: SEED_AT }));
  Object.entries(saved).forEach(([id, v]) => { if (v && v.s) out[id] = v; else delete out[id]; });   // a saved blank clears a starting status
  return out;
};

export default async (req: Request, context: Context) => {
  const store = getStore({ name: "sales-companies", consistency: "strong" });
  try {
    const hidden: Record<string, any> = (await store.get("hidden", { type: "json" })) || {};
    const status: Record<string, any> = (await store.get("status", { type: "json" })) || {};
    if (req.method === "GET") return json({ ok: true, hidden, status: merged(status) });
    if (req.method === "POST") {
      const b: any = await req.json();
      const id = String(b.id || ""), by = decodeURIComponent(context.cookies.get("bmd_user") || "") || "someone", at = new Date().toISOString();
      if (!/^\d{1,20}$/.test(id)) return json({ ok: false, error: "bad request" }, 400);
      if ("status" in b) {
        const s = String(b.status || "");
        if (!["rfp", "proposal", ""].includes(s)) return json({ ok: false, error: "bad request" }, 400);
        status[id] = { s, by, at };
        await store.setJSON("status", status);
      } else {
        if (b.hidden) hidden[id] = { n: String(b.name || "").slice(0, 120), by, at };
        else delete hidden[id];
        await store.setJSON("hidden", hidden);
      }
      return json({ ok: true, hidden, status: merged(status) });
    }
    return json({ ok: false, error: "method not allowed" }, 405);
  } catch (err) {
    return json({ ok: false, error: "storage unavailable" }, 502);
  }
};

export const config: Config = { path: "/api/sales-companies", method: ["GET", "POST"] };
