import type { Config, Context } from "@netlify/functions";
import { getStore } from "@netlify/blobs";

// HubSpot side of the Sales Dashboard's Personnel Moves tab (HUBSPOT_TOKEN; needs contact read and write).
// Nothing here runs on its own: a contact changes only when someone selects the button for that one person.
//
// POST /api/hs-moves { op: "match", people: [{ k, name, org }] }   (at most 25 at a time)
//   -> { ok, ready, matches: { <k>: { status: "contact" | "possible" | "none", contacts: [{ id, name, title, company }] } }, done: { <k>: {...} } }
//      contact  = same name, and the contact's company is the organization in the move
//      possible = same name at a different company (the person may have changed employers, or may be someone else)
//      none     = no contact with that name ("Not a contact in HubSpot" on the tab)
// POST /api/hs-moves { op: "update", k, contactId, move: { name, role, org, action, effective, date, source } }
//   -> { ok, did: [...], done }
//      Only a contact returned by "match" for that same k can be updated. What one click does:
//        a departure (retiring, stepping down, left, resigned)  -> adds a note to the contact; title and company stay
//        any other move, same company                           -> sets Job title, adds a note
//        any other move, different company ("possible")         -> sets Job title and Company name, makes the new
//                                                                  company the contact's primary company when HubSpot has
//                                                                  exactly one company with that name, adds a note
//      The old company stays linked as a non-primary company, and the email address is never changed.
// Matches are kept for 24 hours and updates are recorded in Netlify Blobs store "sales" ("moves-match", "moves-done").

const API = "https://api.hubapi.com";
const TTL = 24 * 3600e3;
const DEPARTURE = new Set(["retiring", "retired", "stepping down", "stepped down", "departed", "departing", "exited", "resigned", "terminated"]);
const PHRASE: Record<string, string> = { named: "Named", appointed: "Appointed", promoted: "Promoted to", joined: "Joined as", retiring: "Retiring as", retired: "Retired as", "stepping down": "Stepping down as", "stepped down": "Stepped down as", departed: "Left the role of", departing: "Leaving the role of", exited: "Left the role of", resigned: "Resigned as", terminated: "Removed as", "expanded role": "Expanded role:", "changed roles": "Now" };
const json = (o: unknown, status = 200) =>
  new Response(JSON.stringify(o), { status, headers: { "content-type": "application/json", "cache-control": "no-store" } });
const core = (n: any) => String(n || "").toLowerCase().replace(/&/g, " and ").replace(/[^a-z0-9' ]+/g, " ").replace(/\b(the|inc|llc|corp|corporation|company|co|of|and)\b/g, " ").replace(/\s+/g, " ").trim();
const sameOrg = (company: string, org: string) => { const c = core(company), o = ` ${core(org)} `; return c.length >= 5 && (o.includes(` ${c} `) || (` ${c} `).includes(` ${core(String(org).split(",")[0])} `)); };
const SUFFIX = /^(jr|sr|ii|iii|iv|md|do|phd|rn|dnp|msn|bsn|pharmd|mba|fache)\.?$/i;
const nameParts = (name: string) => { const p = String(name).replace(/,.*$/, "").split(/\s+/).filter((x) => x && !SUFFIX.test(x)); return { first: p[0] || "", last: p[p.length - 1] || "" }; };
// The title written to HubSpot: the role without the dashboard's own explanations.
const cleanTitle = (role: string) => { const t = String(role || "").replace(/\s*\([^)]*\)/g, "").replace(/,\s*(named to|now also)\b.*$/i, "").trim(); return (t.charAt(0).toUpperCase() + t.slice(1)).slice(0, 200); };

export default async (req: Request, context: Context) => {
  const token = Netlify.env.get("HUBSPOT_TOKEN");
  if (!token) return json({ ok: true, ready: false });
  if (req.method !== "POST") return json({ ok: false, error: "method not allowed" }, 405);
  const auth = { authorization: `Bearer ${token}`, "content-type": "application/json" };
  const store = getStore({ name: "sales", consistency: "strong" });
  const hs = async (path: string, method = "GET", body?: unknown) => {
    // HubSpot allows only a few searches a second, and other tabs' lookups share that limit: wait and try again on 429.
    let r: Response;
    for (let k = 0; ; k++) {
      r = await fetch(API + path, { method, headers: auth, ...(body ? { body: JSON.stringify(body) } : {}) });
      if (r.status !== 429 || k >= 5) break;
      await new Promise((ok) => setTimeout(ok, 700 + k * 500));
    }
    const d: any = r.status === 204 ? {} : await r.json().catch(() => ({}));
    if (!r.ok) { const e: any = new Error(`${method} ${path.split("?")[0]} ${r.status}: ${String(d.message || "").slice(0, 180)}`); e.status = r.status; throw e; }
    return d;
  };
  let b: any; try { b = await req.json(); } catch { return json({ ok: false, error: "bad request" }, 400); }
  const cache: Record<string, any> = (await store.get("moves-match", { type: "json" }).catch(() => null)) || {};
  const done: Record<string, any> = (await store.get("moves-done", { type: "json" }).catch(() => null)) || {};

  try {
    // { op: "orgs", ids: [companyId] } -> { ok, orgs: { <id>: { n, par, pn, kids } } }
    // Parent and child marks for the organizations on the tab, from the "Parent company" link on the HubSpot company record. Saved 12 hours.
    if (b.op === "orgs") {
      const ids: string[] = [...new Set((Array.isArray(b.ids) ? b.ids : []).map(String).filter((x: string) => /^\d{1,20}$/.test(x)))].slice(0, 300) as string[];
      const saved: any = (await store.get("moves-orgs", { type: "json" }).catch(() => null)) || { at: 0, data: {} };
      if (Date.now() - saved.at > TTL / 2) { saved.at = Date.now(); saved.data = {}; }
      const read = async (list: string[], props: string[]) => { const out: any[] = [];
        for (let i = 0; i < list.length; i += 100) out.push(...((await hs("/crm/v3/objects/companies/batch/read", "POST", { properties: props, inputs: list.slice(i, i + 100).map((id) => ({ id })) })).results || []));
        return out; };
      const need = ids.filter((id) => !saved.data[id]);
      if (need.length) {
        (await read(need, ["name", "hs_parent_company_id", "hs_num_child_companies"])).forEach((x: any) => { const p = x.properties || {};
          saved.data[String(x.id)] = { n: String(p.name || "Company record").slice(0, 120), par: String(p.hs_parent_company_id || ""), kids: Number(p.hs_num_child_companies) || 0, pn: "" }; });
        const pIds = [...new Set(need.map((id) => saved.data[id]?.par).filter(Boolean))] as string[];
        const pn: Record<string, string> = {}; pIds.forEach((id) => { if (saved.data[id]) pn[id] = saved.data[id].n; });
        (await read(pIds.filter((id) => !pn[id]), ["name"])).forEach((x: any) => { pn[String(x.id)] = String(x.properties?.name || "Company record").slice(0, 120); });
        need.forEach((id) => { const o = saved.data[id]; if (o?.par) o.pn = pn[o.par] || ""; });
        await store.setJSON("moves-orgs", saved).catch(() => {});
      }
      const orgs: Record<string, any> = {}; ids.forEach((id) => { if (saved.data[id]) orgs[id] = saved.data[id]; });
      return json({ ok: true, ready: true, orgs });
    }
    if (b.op === "match") {
      const people: any[] = Array.isArray(b.people) ? b.people.slice(0, 25) : [];
      const now = Date.now(), matches: Record<string, any> = {}, todo: any[] = [];
      people.forEach((p) => { const k = String(p.k || ""); if (!k) return; const c = cache[k]; if (c && now - c.at < TTL && !b.fresh) matches[k] = c.m; else todo.push({ k, name: String(p.name || ""), org: String(p.org || "") }); });
      // HubSpot allows five "or" groups in one search, so five people are looked up at a time.
      let skipped = 0;
      for (let i = 0; i < todo.length; i += 5) {
        const chunk = todo.slice(i, i + 5).map((p) => ({ ...p, ...nameParts(p.name) })).filter((p) => p.first && p.last);
        if (!chunk.length) continue;
        const find = (ps: any[]) => hs("/crm/v3/objects/contacts/search", "POST", { limit: 100, properties: ["firstname", "lastname", "jobtitle", "company"],
          filterGroups: ps.map((p) => ({ filters: [{ propertyName: "firstname", operator: "EQ", value: p.first }, { propertyName: "lastname", operator: "EQ", value: p.last }] })) });
        // If HubSpot turns down a group of five, look each person up alone so one name can't hold up the rest.
        const d: any = { results: [] }; let checked = chunk;
        try { d.results = (await find(chunk)).results || []; }
        catch (e: any) {
          if (e?.status === 401 || e?.status === 403 || e?.status === 429) throw e;
          console.log(`hs-moves match group failed, trying one at a time: ${String(e?.message || e).slice(0, 240)}`);
          checked = [];
          for (const p of chunk) {
            try { d.results.push(...((await find([p])).results || [])); checked.push(p); }
            catch (e2: any) { if (e2?.status === 401 || e2?.status === 403 || e2?.status === 429) throw e2; skipped++; console.log(`hs-moves match skipped one person: ${String(e2?.message || e2).slice(0, 240)}`); }
          }
        }
        checked.forEach((p) => {
          const hits = (d.results || []).filter((c: any) => String(c.properties?.firstname || "").trim().toLowerCase() === p.first.toLowerCase() && String(c.properties?.lastname || "").trim().toLowerCase() === p.last.toLowerCase())
            .map((c: any) => ({ id: String(c.id), name: `${c.properties.firstname || ""} ${c.properties.lastname || ""}`.trim(), title: c.properties.jobtitle || "", company: c.properties.company || "" }));
          const same = hits.filter((c: any) => sameOrg(c.company, p.org));
          const m = same.length ? { status: "contact", contacts: same.slice(0, 2) } : hits.length ? { status: "possible", contacts: hits.slice(0, 3) } : { status: "none", contacts: [] };
          matches[p.k] = m; cache[p.k] = { at: now, m };
        });
        // Saved after every group, so a retry picks up where the last attempt stopped.
        await store.setJSON("moves-match", cache).catch(() => {});
      }
      const mine: Record<string, any> = {}; people.forEach((p) => { if (done[p.k]) mine[p.k] = done[p.k]; });
      return json({ ok: true, ready: true, matches, done: mine, skipped });
    }

    if (b.op === "update") {
      const k = String(b.k || ""), id = String(b.contactId || ""), mv = b.move || {};
      const cand = (cache[k]?.m?.contacts || []).find((c: any) => c.id === id);
      if (!k || !/^\d{1,20}$/.test(id) || !cand) return json({ ok: false, error: "That contact isn't a match for this move. Refresh the page and try again." }, 400);
      const who = decodeURIComponent(context.cookies.get("bmd_user") || "") || "someone";
      const action = String(mv.action || ""), role = String(mv.role || ""), org = String(mv.org || ""), orgShort = org.split(",")[0].trim().slice(0, 120);
      const title = cleanTitle(role), leaving = DEPARTURE.has(action), moved = cache[k].m.status === "possible";
      const did: string[] = [];
      if (!leaving) {
        const props: Record<string, string> = { jobtitle: title };
        if (moved) props.company = orgShort;
        await hs(`/crm/v3/objects/contacts/${id}`, "PATCH", { properties: props });
        did.push(`Job title set to "${title}"`); if (moved) did.push(`Company name set to "${orgShort}"`);
        if (moved) {
          // Make the new company the primary company, only when HubSpot has exactly one company by that name.
          try {
            const c = await hs("/crm/v3/objects/companies/search", "POST", { limit: 3, properties: ["name"], filterGroups: [{ filters: [{ propertyName: "name", operator: "EQ", value: orgShort }] }] });
            const exact = (c.results || []).filter((x: any) => core(x.properties?.name) === core(orgShort));
            if (exact.length === 1) { await hs(`/crm/v4/objects/contacts/${id}/associations/companies/${exact[0].id}`, "PUT", [{ associationCategory: "HUBSPOT_DEFINED", associationTypeId: 1 }]); did.push(`Primary company changed to ${exact[0].properties.name}`); }
            else did.push(exact.length ? `HubSpot has ${exact.length} companies named ${orgShort}, so the company link was left for you to set` : `No company record named ${orgShort} in HubSpot, so the company link was left for you to set`);
          } catch (e: any) { did.push(`Company link not changed (${String(e?.message || e).slice(0, 100)})`); }
        }
      }
      const esc = (s: string) => s.replace(/[&<>]/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[ch] as string));
      const body = `<p><b>Personnel move${mv.source ? `, reported by ${esc(String(mv.source))}` : ""}${mv.date ? ` (week ending ${esc(String(mv.date))})` : ""}:</b> ${esc(PHRASE[action] || action)} ${esc(role)}, ${esc(org)}${mv.effective ? `, effective ${esc(String(mv.effective))}` : ""}.</p>`
        + `<p>Before this update: ${esc(cand.title || "no title")} at ${esc(cand.company || "no company")}.${moved && !leaving ? " The email address on this record may belong to the previous employer." : ""}${leaving ? " Title and company were not changed." : ""}</p>`
        + `<p>Recorded from the Boldt Sales Dashboard by ${esc(who)}.</p>`;
      try {
        await hs("/crm/v3/objects/notes", "POST", { properties: { hs_timestamp: new Date().toISOString(), hs_note_body: body }, associations: [{ to: { id }, types: [{ associationCategory: "HUBSPOT_DEFINED", associationTypeId: 202 }] }] });
        did.push("Note added to the contact");
      } catch (e: any) { did.push(`Note not added (${String(e?.message || e).slice(0, 100)})`); if (leaving) throw e; }
      done[k] = { by: who, at: new Date().toISOString(), contactId: id, did };
      await store.setJSON("moves-done", done);
      if (!leaving) { cache[k] = { at: Date.now(), m: { status: "contact", contacts: [{ ...cand, title, company: moved ? orgShort : cand.company }] } }; await store.setJSON("moves-match", cache); }
      console.log(`hs-moves update contact=${id} by=${who} did=${did.length}`);
      return json({ ok: true, did, done: { [k]: done[k] }, match: cache[k]?.m });
    }
    return json({ ok: false, error: "bad request" }, 400);
  } catch (e: any) {
    const detail = String(e?.message || e).slice(0, 240);
    console.log(`hs-moves ${b?.op} failed: ${detail}`);
    const perm = e?.status === 403 || e?.status === 401;
    return json({ ok: false, ready: true, permission: perm, error: perm ? "The dashboard isn't allowed to read or change HubSpot contacts yet." : "HubSpot didn't accept that. Nothing else was changed.", detail }, perm ? 200 : 502);
  }
};

export const config: Config = { path: "/api/hs-moves", method: ["POST"] };
