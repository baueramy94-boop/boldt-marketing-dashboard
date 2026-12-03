import type { Config, Context } from "@netlify/functions";
import { flagStore, runCheck } from "../lib/flags-common.mts";

/*
 * Red flags (Amy, Dec 3, 2026): problems that need action fast, like the LinkedIn ad account going on hold, shown as a banner
 * on every dashboard page and, with an explanation, in the executive summary.
 *
 * Two sources, merged here:
 *  - Automatic: a delivery check on LinkedIn Ads and Google Ads (Windsor.ai, account totals by day, last 60 days). A run of
 *    days with no impressions, after the platform was delivering, is a flag ("<platform>-stop-<first day>"). It runs every
 *    hour (flags-check, scheduled) and whenever the page asks and the last check is over an hour old. Result in Netlify
 *    Blobs store "flags", key "auto".
 *  - Automatic, once a day: dated wording in running ads (LinkedIn headline, intro text and landing page; Google RSA
 *    headlines, descriptions and final URLs, healthcare only). A past year, this year in Nov/Dec, a passed date, quarter or
 *    season is a flag ("msg-<platform>-<term>", kind "messaging", out of the executive summary by default). See
 *    messagingCheck in lib/flags-common.mts.
 *  - Added by hand on the dashboard (key "manual").
 * Edits to any flag (title, explanation, impact, what we're doing, resolved, include in the executive summary, hidden) are
 * kept by id in key "over", so the check can run again without losing them.
 *
 * GET  /api/flags                -> { ok, flags: [...], checkedAt }
 * POST /api/flags { action: add, flag } | { action: edit, id, flag } | { action: status, id, status: open|resolved }
 *                 | { action: exec, id, exec: bool } | { action: hide, id } | { action: check }
 * A flag: { id, src: auto|manual, area, title, start, end (blank while it's still happening), detail, impact, action,
 *           status, exec, by, at }
 */

const json = (o: unknown, status = 200) => new Response(JSON.stringify(o), { status, headers: { "content-type": "application/json", "cache-control": "no-store" } });
const iso = (d: Date) => d.toISOString().slice(0, 10);
const cut = (v: any, n: number) => String(v ?? "").replace(/\s+/g, " ").trim().slice(0, n);
function merged(auto: any, manual: any[], over: Record<string, any>) {
  // ov = fields someone changed on the dashboard (the page lets those win over any text written into the month's data file)
  return [...((auto && auto.flags) || []), ...manual].map(f => ({ ...f, ...(over[f.id] || {}), ov: Object.keys(over[f.id] || {}).filter(k => k !== "by" && k !== "at") })).filter(f => !f.hidden)
    .sort((a, b) => (a.status === "open" ? 0 : 1) - (b.status === "open" ? 0 : 1) || String(b.start).localeCompare(String(a.start)));
}

export default async (req: Request, context: Context) => {
  const store = flagStore();
  try {
    if (req.method === "GET") {
      let auto: any = await store.get("auto", { type: "json" }).catch(() => null);
      if (!auto || Date.now() - auto.at > 3600 * 1000) { if (auto) context.waitUntil(runCheck(store).catch(() => {})); else auto = await runCheck(store).catch(() => null); }
      const [manual, over] = await Promise.all([store.get("manual", { type: "json" }).catch(() => null), store.get("over", { type: "json" }).catch(() => null)]);
      return json({ ok: true, flags: merged(auto, manual || [], over || {}), checkedAt: auto ? auto.at : null });
    }
    if (req.method !== "POST") return json({ ok: false, error: "method not allowed" }, 405);
    const b: any = await req.json().catch(() => ({}));
    const user = decodeURIComponent(context.cookies.get("bmd_user") || "") || "someone", at = new Date().toISOString();
    const manual: any[] = (await store.get("manual", { type: "json" }).catch(() => null)) || [];
    const over: Record<string, any> = (await store.get("over", { type: "json" }).catch(() => null)) || {};
    const clean = (f: any) => {
      const o: any = {};
      for (const [k, n] of [["title", 200], ["area", 60], ["detail", 1500], ["impact", 800], ["action", 800]] as const) if (f[k] != null) o[k] = cut(f[k], n);
      for (const k of ["start", "end"]) if (f[k] != null) o[k] = /^\d{4}-\d{2}-\d{2}$/.test(String(f[k])) ? String(f[k]) : "";
      if (f.status != null) o.status = f.status === "resolved" ? "resolved" : "open";
      if (f.exec != null) o.exec = !!f.exec;
      return o;
    };
    const id = String(b.id || "");
    if (b.action === "check") { await runCheck(store); }
    else if (b.action === "add") {
      const f = clean(b.flag || {}); if (!f.title) return json({ ok: false, error: "Add a short title." }, 400);
      manual.push({ id: "m" + Date.now().toString(36), src: "manual", area: "Other", start: iso(new Date()), end: "", status: "open", exec: true, ...f, by: user, at });
      await store.setJSON("manual", manual);
    } else if (/^[a-z0-9_-]{3,80}$/i.test(id) && ["edit", "status", "exec", "hide"].includes(b.action)) {
      const ch = b.action === "edit" ? clean(b.flag || {}) : b.action === "status" ? clean({ status: b.status }) : b.action === "exec" ? { exec: !!b.exec } : { hidden: true };
      if (b.action === "edit" && "title" in ch && !ch.title) return json({ ok: false, error: "Add a short title." }, 400);
      const m = manual.find(f => f.id === id);
      if (m) { if (ch.hidden) manual.splice(manual.indexOf(m), 1); else Object.assign(m, ch, { by: user, at }); await store.setJSON("manual", manual); }
      else { over[id] = { ...(over[id] || {}), ...ch, by: user, at }; await store.setJSON("over", over); }
    } else return json({ ok: false, error: "bad request" }, 400);
    const auto: any = await store.get("auto", { type: "json" }).catch(() => null);
    return json({ ok: true, flags: merged(auto, (await store.get("manual", { type: "json" }).catch(() => null)) || [], (await store.get("over", { type: "json" }).catch(() => null)) || {}), checkedAt: auto ? auto.at : null });
  } catch (e: any) {
    console.log(`flags failed: ${e?.message || e}`);
    return json({ ok: false, error: "Red flags couldn't be loaded." }, 502);
  }
};

export const config: Config = { path: "/api/flags", method: ["GET", "POST"] };
