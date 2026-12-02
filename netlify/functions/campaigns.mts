import type { Config, Context } from "@netlify/functions";
import { getStore } from "@netlify/blobs";

// Campaign Builder: shared review state for a campaign's ads, so every edit, approval, note and removal
// saves for everyone who opens the page.
// Netlify Blobs store "campaigns". One key per ad so two people working on different ads never overwrite each other:
//   c/<campaign>/i/<ad id>  -> { status, note, edits, edited, removed, by, at, atFull, savedBy, savedAt }
//                               plus, for pages with "Request an edit" (live ads): base (the ad version the wording belongs to),
//                               req (the last request), eby and eat (who changed the wording and when), hist (the last few
//                               versions of the wording, for Undo)
//   c/<campaign>/bg         -> { bg, by, at }   (white | navy | black background for the sketch, photo and text ads)
// GET  /api/campaigns?c=<campaign>                      -> { ok, state: { bg, items }, now }
// POST /api/campaigns { c, op: "item", id, item }       -> saves one ad's review
// POST /api/campaigns { c, op: "items", items: {id: item} } -> saves several (used by Remove this set)
// POST /api/campaigns { c, op: "bg", bg }               -> saves the background choice
// POST /api/campaigns { c, op: "reset" }                -> clears edits, approvals and notes; removed ads stay removed
// Campaign briefs (New campaign form on the Campaign Builder tab), one key each: b/<brief id>
// GET  /api/campaigns?briefs=1                          -> { ok, briefs: [...] } newest first
// POST /api/campaigns { op: "brief", brief }            -> creates (no id) or updates (id) a brief
// POST /api/campaigns { op: "deletebrief", id }         -> deletes a brief
// Campaign status (status menu on each campaign card), one key each: st/<campaign key or brief id>
// GET  /api/campaigns?status=1                          -> { ok, status: { id: { s, by, at } } }
// POST /api/campaigns { op: "status", id, s }           -> saves the status for everyone
// The edge gate has already checked the site password.

const json = (o: unknown, status = 200) =>
  new Response(JSON.stringify(o), { status, headers: { "content-type": "application/json", "cache-control": "no-store" } });
const CAMP = /^[a-z0-9-]{2,40}$/;
const ID = /^[A-Za-z0-9_-]{2,100}$/;
const STATUS = new Set(["pending", "approved", "changes"]);
const BG = new Set(["light", "navy", "black"]);
const cut = (v: unknown, n: number) => String(v ?? "").slice(0, n);
const BRIEF_ID = /^[a-z0-9-]{3,60}$/;
const LINES = new Set(["Healthcare"]);
const ASSETS = ["ads", "lp", "pdf"];
const TEXT_FIELDS: [string, number][] = [["name", 120], ["audience", 2000], ["offer", 2000], ["messages", 4000], ["proof", 3000], ["photos", 2000], ["mustSay", 2000], ["cantSay", 2000], ["notes", 3000], ["launch", 20]];
function cleanBrief(raw: any) {
  const b: Record<string, unknown> = {};
  for (const [k, n] of TEXT_FIELDS) b[k] = cut(raw?.[k], n).trim();
  b.line = LINES.has(raw?.line) ? raw.line : "Healthcare";
  const a = Array.isArray(raw?.assets) ? raw.assets.filter((x: string) => ASSETS.includes(x)) : ASSETS;
  b.assets = a.length ? a : ASSETS;
  return b;
}
const STATUSES = new Set(["Not started", "In progress", "Ready for review", "Needs edits", "Approved", "On hold", "Live", "Complete"]);
const slug = (s: string) => s.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "").slice(0, 40) || "campaign";

function clean(raw: any) {
  const it: Record<string, unknown> = {};
  if (!raw || typeof raw !== "object") return it;
  it.status = STATUS.has(raw.status) ? raw.status : "pending";
  if (raw.note) it.note = cut(raw.note, 3000);
  if (Array.isArray(raw.edits)) it.edits = raw.edits.slice(0, 60).map((x: unknown) => (x == null ? null : cut(x, 4000)));
  if (raw.edited) it.edited = true;
  if (raw.removed) it.removed = true;
  for (const k of ["by", "at", "atFull", "eby", "eat"]) if (raw[k]) it[k] = cut(raw[k], 80);
  if (raw.base) it.base = cut(raw.base, 40);
  if (raw.req) it.req = cut(raw.req, 600);
  if (Array.isArray(raw.hist)) it.hist = raw.hist.slice(-3).map((h: any) => ({
    edits: Array.isArray(h?.edits) ? h.edits.slice(0, 60).map((x: unknown) => (x == null ? null : cut(x, 4000))) : null,
    req: cut(h?.req, 600), by: cut(h?.by, 80), at: cut(h?.at, 80) }));
  return it;
}

export default async (req: Request, context: Context) => {
  const store = getStore({ name: "campaigns", consistency: "strong" });
  try {
    if (req.method === "GET" && new URL(req.url).searchParams.get("status")) {
      const { blobs } = await store.list({ prefix: "st/" });
      const status: Record<string, unknown> = {};
      await Promise.all(blobs.map(async (x) => { const v = await store.get(x.key, { type: "json" }); if (v) status[x.key.slice(3)] = v; }));
      return json({ ok: true, status });
    }
    if (req.method === "GET" && new URL(req.url).searchParams.get("briefs")) {
      const { blobs } = await store.list({ prefix: "b/" });
      const briefs: any[] = [];
      await Promise.all(blobs.map(async (x) => { const v = await store.get(x.key, { type: "json" }); if (v) briefs.push(v); }));
      briefs.sort((a, b) => String(b.createdAt).localeCompare(String(a.createdAt)));
      return json({ ok: true, briefs });
    }
    if (req.method === "GET") {
      const c = new URL(req.url).searchParams.get("c") || "";
      if (!CAMP.test(c)) return json({ ok: false, error: "bad request" }, 400);
      const pre = `c/${c}/i/`;
      const { blobs } = await store.list({ prefix: pre });
      const items: Record<string, unknown> = {};
      await Promise.all(blobs.map(async (b) => { const v = await store.get(b.key, { type: "json" }); if (v) items[b.key.slice(pre.length)] = v; }));
      const bg: any = (await store.get(`c/${c}/bg`, { type: "json" })) || {};
      return json({ ok: true, state: { bg: BG.has(bg.bg) ? bg.bg : "light", items }, now: new Date().toISOString() });
    }
    if (req.method !== "POST") return json({ ok: false, error: "method not allowed" }, 405);
    const b: any = await req.json().catch(() => ({}));
    const c = String(b.c || ""), op = String(b.op || "");
    const user = decodeURIComponent(context.cookies.get("bmd_user") || "") || "someone";
    const now = new Date().toISOString();
    if (op === "brief") {
      const fields = cleanBrief(b.brief || {});
      if (!fields.name) return json({ ok: false, error: "Give the campaign a name." }, 400);
      let id = String(b.brief?.id || "");
      let prev: any = null;
      if (id) { if (!BRIEF_ID.test(id)) return json({ ok: false, error: "bad request" }, 400); prev = await store.get(`b/${id}`, { type: "json" }); if (!prev) return json({ ok: false, error: "That campaign no longer exists." }, 404); }
      else id = `${slug(String(fields.name))}-${Date.now().toString(36).slice(-5)}`;
      const brief = { ...fields, id, createdBy: prev?.createdBy || user, createdAt: prev?.createdAt || now, updatedBy: user, updatedAt: now };
      await store.setJSON(`b/${id}`, brief);
      return json({ ok: true, brief });
    }
    if (op === "status") {
      const id = String(b.id || "");
      if (!BRIEF_ID.test(id) || !STATUSES.has(b.s)) return json({ ok: false, error: "bad request" }, 400);
      const v = { s: b.s, by: user, at: now };
      await store.setJSON(`st/${id}`, v);
      return json({ ok: true, status: v });
    }
    if (op === "deletebrief") {
      const id = String(b.id || "");
      if (!BRIEF_ID.test(id)) return json({ ok: false, error: "bad request" }, 400);
      await store.delete(`b/${id}`);
      await store.delete(`st/${id}`);
      return json({ ok: true });
    }
    if (!CAMP.test(c)) return json({ ok: false, error: "bad request" }, 400);
    const put = (id: string, raw: any) => store.setJSON(`c/${c}/i/${id}`, { ...clean(raw), savedBy: user, savedAt: now });
    if (op === "item") {
      const id = String(b.id || "");
      if (!ID.test(id)) return json({ ok: false, error: "bad request" }, 400);
      await put(id, b.item);
      return json({ ok: true, savedAt: now });
    }
    if (op === "items") {
      const entries = Object.entries(b.items || {}).filter(([id]) => ID.test(id)).slice(0, 100);
      if (!entries.length) return json({ ok: false, error: "bad request" }, 400);
      await Promise.all(entries.map(([id, raw]) => put(id, raw)));
      return json({ ok: true, savedAt: now });
    }
    if (op === "bg") {
      if (!BG.has(b.bg)) return json({ ok: false, error: "bad request" }, 400);
      await store.setJSON(`c/${c}/bg`, { bg: b.bg, by: user, at: now });
      return json({ ok: true, savedAt: now });
    }
    if (op === "reset") {
      const pre = `c/${c}/i/`;
      const { blobs } = await store.list({ prefix: pre });
      await Promise.all(blobs.map(async (x) => {
        const v: any = await store.get(x.key, { type: "json" });
        if (v && v.removed) await store.setJSON(x.key, { status: "pending", removed: true, by: v.by || "", atFull: v.atFull || "", savedBy: user, savedAt: now });
        else await store.delete(x.key);
      }));
      return json({ ok: true, savedAt: now });
    }
    return json({ ok: false, error: "bad request" }, 400);
  } catch {
    return json({ ok: false, error: "storage unavailable" }, 502);
  }
};

export const config: Config = { path: "/api/campaigns", method: ["GET", "POST"] };
