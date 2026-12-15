import type { Config } from "@netlify/functions";
import { getStore } from "@netlify/blobs";

// Company meetings and outreach for the Sales Dashboard's Companies tab, live from HubSpot with HUBSPOT_TOKEN.
// GET /api/hs-accounts -> { ok, ready, asOf, today, reps: [{ id, name }],
//     companies: [{ id, n, d, loc, last,                      name, domain, "City, ST", HubSpot's last contacted day
//                   m:  [[day, rep, flag]],                   meetings in the past 12 months (flag "ns" = no-show)
//                   up: [[day, rep]],                         meetings on the calendar from today on
//                   c:  [[day, rep]], e: [[day, rep]],        calls and 1:1 emails sent in the past 90 days
//                   t:  [[day, rep, type, state]] }],         open tasks due in the past 30 days or later (state "w" = in progress or waiting)
//     partial, health: [...] }
// rep is the index into reps. Days are Central time, "YYYY-MM-DD". A record linked to two companies counts under both.
// Returned: company names and dates only. No contacts, meeting titles, email subjects or bodies, or task titles.
// Rules match hs-sales.mts (keep both in step with RUNBOOK.md, "Sales Dashboard"):
//   Meetings  owned by Chris White or Heidi Lau, by start time, canceled left out; a no-show is kept and flagged.
//   Calls     logged calls owned by the rep, inbound and canceled left out.   Emails  1:1 emails the rep sent (EMAIL).
//   Tasks     not Completed. In progress, Waiting and Deferred are kept and flagged, so they never read as overdue.
// The four pulls (meetings, outreach, tasks, company names) are saved in Netlify Blobs store "sales" and rebuilt a few
// seconds at a time; the page asks again while partial. ?fresh=1 skips the saved copies.

const API = "https://api.hubapi.com";
const REPS = [{ id: "128093036", name: "Chris White" }, { id: "86474451", name: "Heidi Lau" }];
const DAY = 864e5, BUDGET_MS = 7500;
const RFP_SEED: Record<string, string> = { "15571541797": "rfp", "8827783200": "rfp", "917187127": "proposal", "40788658193": "proposal" }; // same list as sales-companies.mts
const TTL = { meet: 60 * 60e3, out: 30 * 60e3, tasks: 15 * 60e3, co: 12 * 3600e3 };
const TASK_TYPE: Record<string, string> = { CALL: "Call", EMAIL: "Email", TODO: "To-do", MEETING: "Meeting", LINKED_IN: "LinkedIn", LINKED_IN_MESSAGE: "LinkedIn", LINKED_IN_CONNECT: "LinkedIn" };
const WORKING = new Set(["IN_PROGRESS", "WAITING", "DEFERRED"]);

const json = (o: unknown, status = 200) =>
  new Response(JSON.stringify(o), { status, headers: { "content-type": "application/json", "cache-control": "private, max-age=60" } });
const ms = (v: any) => (v ? (/^\d+$/.test(String(v)) ? Number(v) : Date.parse(String(v))) : NaN);
const fmtCT = new Intl.DateTimeFormat("en-CA", { timeZone: "America/Chicago", year: "numeric", month: "2-digit", day: "2-digit" });
const dayCT = (t: number) => fmtCT.format(new Date(t));
const sleep = (n: number) => new Promise((r) => setTimeout(r, n));

export default async (req: Request) => {
  const token = Netlify.env.get("HUBSPOT_TOKEN");
  if (!token) return json({ ok: true, ready: false });
  const auth = { authorization: `Bearer ${token}`, "content-type": "application/json" };
  const store = getStore("sales");
  const fresh = new URL(req.url).searchParams.get("fresh") === "1";
  const t0 = Date.now(), now = t0, left = () => BUDGET_MS - (Date.now() - t0);
  const health: string[] = [];
  const ids = REPS.map((r) => r.id), ri = (id: any) => ids.indexOf(String(id));
  const ownerIn = { propertyName: "hubspot_owner_id", operator: "IN", values: ids };

  const hs = async (path: string, body?: unknown) => {
    for (let k = 0; ; k++) {
      const r = await fetch(API + path, body ? { method: "POST", headers: auth, body: JSON.stringify(body) } : { headers: auth });
      if (r.status === 429 && k < 4) { await sleep(600 + k * 400); continue; }
      if (!r.ok && r.status !== 207) throw new Error(`${path.split("?")[0]} ${r.status}: ${String(((await r.json().catch(() => ({}))) as any).message || "").slice(0, 160)}`);
      return (await r.json()) as any;
    }
  };
  const searchAll = async (obj: string, props: string[], filters: any[], maxPages: number) => {
    const out: any[] = []; let after: string | undefined;
    for (let p = 0; p < maxPages; p++) {
      const d = await hs(`/crm/v3/objects/${obj}/search`, { limit: 200, after, properties: props, sorts: [{ propertyName: "hs_timestamp", direction: "DESCENDING" }], filterGroups: [{ filters }] });
      out.push(...(d.results || [])); after = d.paging?.next?.after;
      if (!after) return { rows: out, truncated: false };
    }
    return { rows: out, truncated: true };
  };
  // Record id -> company ids.
  const companiesOf = async (obj: string, recIds: string[]) => {
    const map: Record<string, string[]> = {};
    for (let i = 0; i < recIds.length; i += 1000) {
      const d = await hs(`/crm/v4/associations/${obj}/companies/batch/read`, { inputs: recIds.slice(i, i + 1000).map((id) => ({ id })) });
      (d.results || []).forEach((x: any) => { map[String(x.from?.id)] = [...new Set((x.to || []).map((t: any) => String(t.toObjectId)))] as string[]; });
    }
    return map;
  };
  const saved = async (key: string, ttl: number) => { if (fresh) return null; const c: any = await store.get(key, { type: "json" }).catch(() => null); return c && now - c.at < ttl ? c.data : null; };
  const stale = async (key: string) => ((await store.get(key, { type: "json" }).catch(() => null)) as any)?.data || null;
  // Build one pull, or fall back to the last saved copy when HubSpot fails or time runs short.
  let partial = false;
  const stage = async (key: string, ttl: number, label: string, build: () => Promise<any>) => {
    const hit = await saved(key, ttl); if (hit) return hit;
    if (left() < 3000) { partial = true; return await stale(key); }
    try { const data = await build(); await store.setJSON(key, { at: Date.now(), data }); return data; }
    catch (e: any) { health.push(`${label} could not be read (${String(e?.message || e).slice(0, 150)}).`); return await stale(key); }
  };

  try {
    // 1. Meetings: the past 12 months and everything on the calendar ahead.
    const meet = await stage("acc-meet", TTL.meet, "Meetings", async () => {
      const r = await searchAll("meetings", ["hs_timestamp", "hs_meeting_start_time", "hs_meeting_outcome", "hubspot_owner_id"],
        [ownerIn, { propertyName: "hs_timestamp", operator: "GTE", value: String(now - 366 * DAY) }], 15);
      const rows = r.rows.filter((x) => String(x.properties?.hs_meeting_outcome || "").toUpperCase() !== "CANCELED" && ri(x.properties?.hubspot_owner_id) >= 0);
      const co = await companiesOf("meetings", rows.map((x) => String(x.id)));
      return { truncated: r.truncated, items: rows.map((x) => { const p = x.properties || {}; return { t: ms(p.hs_meeting_start_time) || ms(p.hs_timestamp), r: ri(p.hubspot_owner_id), ns: String(p.hs_meeting_outcome || "").toUpperCase() === "NO_SHOW", co: co[String(x.id)] || [] }; }) };
    });
    // 2. Outreach: calls and 1:1 emails sent in the past 90 days.
    const out = await stage("acc-out", TTL.out, "Calls and emails", async () => {
      const range = [{ propertyName: "hs_timestamp", operator: "GTE", value: String(now - 91 * DAY) }, { propertyName: "hs_timestamp", operator: "LTE", value: String(now) }];
      const [calls, emails] = await Promise.all([
        searchAll("calls", ["hs_timestamp", "hs_call_direction", "hs_call_status", "hubspot_owner_id"], [ownerIn, ...range], 10),
        searchAll("emails", ["hs_timestamp", "hubspot_owner_id"], [ownerIn, ...range, { propertyName: "hs_email_direction", operator: "EQ", value: "EMAIL" }], 15)]);
      const cRows = calls.rows.filter((x) => { const p = x.properties || {}; return String(p.hs_call_direction || "").toUpperCase() !== "INBOUND" && String(p.hs_call_status || "").toUpperCase() !== "CANCELED"; });
      const [cc, ec] = await Promise.all([companiesOf("calls", cRows.map((x) => String(x.id))), companiesOf("emails", emails.rows.map((x) => String(x.id)))]);
      const pack = (rows: any[], co: Record<string, string[]>) => rows.filter((x) => ri(x.properties?.hubspot_owner_id) >= 0).map((x) => ({ t: ms(x.properties?.hs_timestamp), r: ri(x.properties?.hubspot_owner_id), co: co[String(x.id)] || [] }));
      return { truncated: calls.truncated || emails.truncated, calls: pack(cRows, cc), emails: pack(emails.rows, ec) };
    });
    // 3. Scheduled: open tasks due in the past 30 days or later.
    const tasks = await stage("acc-tasks", TTL.tasks, "Open tasks", async () => {
      const r = await searchAll("tasks", ["hs_timestamp", "hs_task_status", "hs_task_type", "hubspot_owner_id"],
        [ownerIn, { propertyName: "hs_task_status", operator: "NEQ", value: "COMPLETED" }, { propertyName: "hs_timestamp", operator: "GTE", value: String(now - 30 * DAY) }], 8);
      const rows = r.rows.filter((x) => ri(x.properties?.hubspot_owner_id) >= 0);
      const co = await companiesOf("tasks", rows.map((x) => String(x.id)));
      return { truncated: r.truncated, items: rows.map((x) => { const p = x.properties || {}; return { t: ms(p.hs_timestamp), r: ri(p.hubspot_owner_id), ty: TASK_TYPE[String(p.hs_task_type || "TODO").toUpperCase()] || "Other", w: WORKING.has(String(p.hs_task_status || "").toUpperCase()), co: co[String(x.id)] || [] }; }) };
    });

    // 4. Roll up by company.
    const C: Record<string, any> = {}, un = { meetings: 0, calls: 0, emails: 0, tasks: 0 };
    const at = (id: string) => C[id] || (C[id] = { id, m: [], up: [], c: [], e: [], t: [] });
    const today = dayCT(now);
    (meet?.items || []).forEach((x: any) => { if (!x.t) return; if (!x.co.length) { un.meetings++; return; } const d = dayCT(x.t);
      x.co.forEach((id: string) => { if (x.t > now) at(id).up.push([d, x.r]); else if (x.t >= now - 365 * DAY) at(id).m.push(x.ns ? [d, x.r, "ns"] : [d, x.r]); }); });
    (out?.calls || []).forEach((x: any) => { if (!x.co.length) { un.calls++; return; } x.co.forEach((id: string) => at(id).c.push([dayCT(x.t), x.r])); });
    (out?.emails || []).forEach((x: any) => { if (!x.co.length) { un.emails++; return; } x.co.forEach((id: string) => at(id).e.push([dayCT(x.t), x.r])); });
    (tasks?.items || []).forEach((x: any) => { if (!x.t) return; if (!x.co.length) { un.tasks++; return; } x.co.forEach((id: string) => at(id).t.push(x.w ? [dayCT(x.t), x.r, x.ty, "w"] : [dayCT(x.t), x.r, x.ty])); });
    if (!meet || !out || !tasks) partial = partial || !health.length;

    // 4b. Companies with an open RFP or proposal always show, even with no recent activity (see sales-companies.mts).
    try {
      const st: any = (await getStore({ name: "sales-companies", consistency: "strong" }).get("status", { type: "json" })) || {};
      const ids2 = new Set(Object.keys(RFP_SEED)); Object.entries(st).forEach(([id, v]: any) => (v && v.s ? ids2.add(id) : ids2.delete(id)));
      ids2.forEach((id) => at(id));
    } catch (e: any) { health.push(`RFP and proposal statuses could not be read (${String(e?.message || e).slice(0, 120)}).`); }

    // 5. Company names (saved for 12 hours; only companies not seen before are looked up).
    const coIds = Object.keys(C);
    const coSaved: any = (await store.get("acc-co", { type: "json" }).catch(() => null)) || { at: 0, data: {} };
    if (fresh || now - coSaved.at > TTL.co) { coSaved.data = {}; coSaved.at = now; }
    // "par" (the parent company's id) was added later: records saved without it are read again.
    const need = coIds.filter((id) => !coSaved.data[id] || coSaved.data[id].par === undefined);
    coSaved.pn = coSaved.pn || {};
    if (need.length && left() > 1500) {
      try {
        for (let i = 0; i < need.length && left() > 800; i += 100) {
          const d = await hs(`/crm/v3/objects/companies/batch/read`, { properties: ["name", "domain", "city", "state", "notes_last_contacted", "hs_parent_company_id", "hs_num_child_companies"], inputs: need.slice(i, i + 100).map((id) => ({ id })) });
          (d.results || []).forEach((x: any) => { const p = x.properties || {}; const lc = ms(p.notes_last_contacted);
            coSaved.data[String(x.id)] = { n: String(p.name || p.domain || "Company record").slice(0, 120), d: p.domain || "", loc: [p.city, p.state].filter(Boolean).join(", "), last: lc ? dayCT(lc) : "",
              par: String(p.hs_parent_company_id || ""), kids: Number(p.hs_num_child_companies) || 0 }; });
        }
        // Parent companies that have no activity of their own still need a name for the "Parent:" line.
        const pNeed = [...new Set(Object.values(coSaved.data).map((c: any) => c.par).filter((id: any) => id && !coSaved.data[id] && !coSaved.pn[id]))] as string[];
        for (let i = 0; i < pNeed.length && left() > 800; i += 100) {
          const d = await hs(`/crm/v3/objects/companies/batch/read`, { properties: ["name", "domain"], inputs: pNeed.slice(i, i + 100).map((id) => ({ id })) });
          (d.results || []).forEach((x: any) => { coSaved.pn[String(x.id)] = String(x.properties?.name || x.properties?.domain || "Company record").slice(0, 120); });
        }
        await store.setJSON("acc-co", coSaved);
      } catch (e: any) { health.push(`Company names could not be read (${String(e?.message || e).slice(0, 150)}).`); }
    }
    if (coIds.some((id) => !coSaved.data[id])) partial = partial || !health.some((h) => h.startsWith("Company names"));
    // Boldt's own company record is left out, along with any company whose name hasn't loaded yet.
    const companies = coIds.filter((id) => coSaved.data[id] && !/boldt/i.test(`${coSaved.data[id].n} ${coSaved.data[id].d}`)).map((id) => {
      const c = C[id]; ["m", "up", "c", "e", "t"].forEach((k) => c[k].sort((a: any, b: any) => (k === "up" || k === "t" ? a[0].localeCompare(b[0]) : b[0].localeCompare(a[0]))));
      const co = coSaved.data[id], par = co.par || "";
      return { ...c, ...co, par, pn: par ? coSaved.data[par]?.n || coSaved.pn[par] || "" : "", kids: co.kids || 0 }; });

    if (meet?.truncated) health.push("More meetings than one pull returns; older meetings in the 12 months are missing.");
    if (out?.truncated) health.push("More calls or emails in 90 days than one pull returns; the oldest are missing.");
    if (tasks?.truncated) health.push("More than 1,600 open tasks due in the window; later ones are missing.");
    const u = Object.entries(un).filter(([, v]) => v).map(([k, v]) => `${v} ${k}`);
    if (u.length) health.push(`Not linked to a company in HubSpot, so not shown on the Companies tab: ${u.join(", ")}.`);
    console.log(`hs-accounts companies=${companies.length} partial=${partial} ms=${Date.now() - t0}${health.length ? " | " + health.join(" | ") : ""}`);
    return json({ ok: true, ready: true, asOf: now, today, reps: REPS, companies, partial, health });
  } catch (e: any) {
    const detail = String(e?.message || e).slice(0, 300);
    console.log(`hs-accounts failed: ${detail}`);
    return json({ ok: false, ready: true, error: "Couldn't read company activity from HubSpot.", detail }, 502);
  }
};

export const config: Config = { path: "/api/hs-accounts", method: ["GET"] };
