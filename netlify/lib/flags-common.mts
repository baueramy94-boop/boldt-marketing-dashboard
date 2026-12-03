import { getStore } from "@netlify/blobs";

// Red flag delivery check, shared by flags.mts (/api/flags) and flags-check.mts (scheduled). See flags.mts.
export const flagStore = () => getStore({ name: "flags", consistency: "strong" });
const iso = (d: Date) => d.toISOString().slice(0, 10);
const DAY = 864e5;
const fmt = (s: string) => { const d = new Date(s + "T12:00:00Z"); return d.toLocaleDateString("en-US", { month: "short", day: "numeric", timeZone: "UTC" }); };

async function daily(platform: "linkedin" | "google_ads", from: string, to: string): Promise<Record<string, number> | null> {
  const key = Netlify.env.get("WINDSOR_API_KEY"); if (!key) return null;
  const u = new URL(`${Netlify.env.get("WINDSOR_BASE") || "https://connectors.windsor.ai"}/${platform}`);
  u.searchParams.set("api_key", key); u.searchParams.set("fields", "date,impressions,spend");
  u.searchParams.set("date_from", from); u.searchParams.set("date_to", to);
  const r = await fetch(u); if (!r.ok) throw new Error(`${platform} ${r.status}`);
  const out: Record<string, number> = {};
  for (const x of ((await r.json()).data || [])) { const d = String(x.date || "").slice(0, 10); if (d) out[d] = (out[d] || 0) + (+x.impressions || 0); }
  return out;
}

// Runs of days with no impressions. A run counts only if the platform delivered on at least 3 of the 7 days before it,
// so a campaign that was never running isn't flagged. Today is left out (the day isn't over and data arrives late).
function stops(imp: Record<string, number>, from: Date, today: Date) {
  const days: string[] = []; for (let t = from.getTime(); t < today.getTime(); t += DAY) days.push(iso(new Date(t)));
  const on = (d: string) => (imp[d] || 0) > 0, runs: { start: string; end: string; open: boolean; n: number }[] = [];
  for (let i = 0; i < days.length; i++) {
    if (on(days[i])) continue;
    const before = days.slice(Math.max(0, i - 7), i).filter(on).length; if (before < 3) continue;
    let j = i; while (j + 1 < days.length && !on(days[j + 1])) j++;
    const open = j === days.length - 1 && !on(iso(today));        // nothing since, not even today so far
    runs.push({ start: days[i], end: open ? "" : days[j], open, n: j - i + 1 }); i = j;
  }
  return runs;
}

/* ---------- Dated messaging (Dec 3, 2026) ----------
   Once a day the check reads the text of every LinkedIn and Google ad that ran in the last 14 days and looks for wording that
   has gone out of date: a year that has passed ("2025"), this year's number in November or December ("2026 Outlook" needs to
   become 2027), a month and day that has passed ("Join us Oct 15"), or a past quarter or season ("this fall", "Q3").
   Years after "since", "founded", "established", "completed", "delivered", "named", "ranked" or "award" are left alone (those
   are track record). One flag per platform and dated term, listing the ads; it resolves itself once those ads stop running
   or are changed. These flags start out of the executive summary. */
const MON = ["jan","feb","mar","apr","may","jun","jul","aug","sep","oct","nov","dec"];
const KEEP = /\b(since|founded|established|est\.|completed|delivered|opened|named|ranked|awards?|awarded|winner|history|anniversary)\b/i;
export function datedTerms(text: string, now: Date) {
  const out: { term: string; why: string; fix: string }[] = [], y = now.getUTCFullYear(), m = now.getUTCMonth();
  const t = String(text || "");
  for (const x of t.matchAll(/\b(20[1-4]\d)\b/g)) {
    const yr = +x[1], before = t.slice(Math.max(0, (x.index || 0) - 40), x.index);
    if (KEEP.test(before)) continue;
    if (yr < y) out.push({ term: String(yr), why: `${yr}, which has passed`, fix: `Update to ${y} or ${y + 1}, or remove the year` });
    else if (yr === y && m >= 10) out.push({ term: String(yr), why: `${yr}, which goes out of date on January 1`, fix: `Switch to ${y + 1}` });
  }
  for (const x of t.matchAll(/\b(Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|June?|July?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\.?\s+(\d{1,2})(?:st|nd|rd|th)?\b(?!,?\s*20\d\d)/gi)) {
    // a date up to 4 months back has passed; anything earlier in the year reads as next year's ("Jan 20" in December)
    const mi = MON.indexOf(x[1].slice(0, 3).toLowerCase()), d = new Date(Date.UTC(y, mi, +x[2])), ago = (now.getTime() - d.getTime()) / 864e5;
    if (ago > 1 && ago < 120) out.push({ term: x[0], why: `${x[0]}, which has passed`, fix: "Update the date or remove it" });
  }
  const q = Math.floor(m / 3) + 1;
  for (const x of t.matchAll(/\bQ([1-4])\b/g)) if (+x[1] < q) out.push({ term: `Q${x[1]}`, why: `Q${x[1]}, which has ended`, fix: "Update the quarter or remove it" });
  const season = [ "winter","winter","spring","spring","spring","summer","summer","summer","fall","fall","fall","winter" ][m];
  for (const x of t.matchAll(/\bthis (spring|summer|fall|autumn|winter)\b/gi)) { const s2 = x[1].toLowerCase() === "autumn" ? "fall" : x[1].toLowerCase(); if (s2 !== season) out.push({ term: x[0], why: `"${x[0]}", but it's ${season} now`, fix: "Update the timing" }); }
  return out;
}
async function windsorRows(platform: string, fields: string[], days: number) {
  const key = Netlify.env.get("WINDSOR_API_KEY"); if (!key) return [];
  const now = new Date(), from = new Date(now.getTime() - days * 864e5);
  const u = new URL(`${Netlify.env.get("WINDSOR_BASE") || "https://connectors.windsor.ai"}/${platform}`);
  u.searchParams.set("api_key", key); u.searchParams.set("fields", fields.join(","));
  u.searchParams.set("date_from", iso(from)); u.searchParams.set("date_to", iso(now));
  const r = await fetch(u); if (!r.ok) throw new Error(`${platform} ${r.status}`);
  return ((await r.json()).data || []).filter((x: any) => (+x.impressions || 0) > 0);
}
const SENIOR = /senior|demand ?gen|youtube/i;
const strs = (v: any) => { try { const a = typeof v === "string" ? JSON.parse(v) : v; return Array.isArray(a) ? a.map((x: any) => typeof x === "string" ? x : x && x.text || "") : [String(v || "")]; } catch { return [String(v || "")]; } };
const unent = (v: any) => String(v ?? "").replace(/&amp;/g, "&").replace(/&#39;|&apos;/g, "'").replace(/&quot;/g, '"').replace(/\s+/g, " ").trim();
// landing pages: only the address people see, not tracking parameters (campaign names in utm tags often carry a year)
const pathOf = (u: string) => unent(u).split(/[?#]/)[0];
export async function messagingCheck(prev: any[]) {
  const now = new Date(), found = new Map<string, any>();
  const addHit = (platform: string, area: string, adId: string, label: string, where: string, text: string) => {
    for (const h of datedTerms(text, now)) {
      const id = `msg-${platform}-${h.term.toLowerCase().replace(/[^a-z0-9]+/g, "-")}`;
      const f = found.get(id) || { id, platform, area, term: h.term, why: h.why, fix: h.fix, ads: new Map<string, any>() };
      const a = f.ads.get(adId) || { label, where: new Set<string>() }; a.where.add(where); f.ads.set(adId, a); found.set(id, f);
    }
  };
  const li = await windsorRows("linkedin", ["creative_id", "campaign", "campaign_group_name", "creative_status", "share_title", "sponsored_creative_content_commentary", "landing_page", "impressions"], 14);
  for (const x of li) {
    if (SENIOR.test(unent(`${x.campaign_group_name || ""} ${x.campaign || ""}`)) || (x.creative_status && x.creative_status !== "ACTIVE")) continue;
    const id = String(x.creative_id || x.share_title), label = unent(x.share_title || x.campaign || "LinkedIn ad").slice(0, 90).replace(/[.\s]+$/, "");
    addHit("linkedin", "LinkedIn Ads", id, label, "headline", unent(x.share_title));
    addHit("linkedin", "LinkedIn Ads", id, label, "intro text", unent(x.sponsored_creative_content_commentary).replace(/https?:\/\/\S+/g, m => pathOf(m)));
    addHit("linkedin", "LinkedIn Ads", id, label, "landing page", pathOf(x.landing_page));
  }
  const go = await windsorRows("google_ads", ["ad_id", "campaign", "ad_group_name", "ad_group_ad_status", "campaign_status", "ad_responsive_search_ad_headlines", "ad_responsive_search_ad_descriptions", "ad_final_urls", "impressions"], 14);
  for (const x of go) {
    if (SENIOR.test(unent(x.campaign)) || (x.ad_group_ad_status && x.ad_group_ad_status !== "ENABLED") || (x.campaign_status && x.campaign_status !== "ENABLED")) continue;
    const id = String(x.ad_id || `${x.campaign}/${x.ad_group_name}`), label = `${unent(x.campaign)}, ${unent(x.ad_group_name)} ad group`.slice(0, 100);
    strs(x.ad_responsive_search_ad_headlines).forEach(h => addHit("google_ads", "Google Ads", id, label, `headline "${unent(h)}"`, unent(h)));
    strs(x.ad_responsive_search_ad_descriptions).forEach(h => addHit("google_ads", "Google Ads", id, label, "description", unent(h)));
    strs(x.ad_final_urls).forEach(h => addHit("google_ads", "Google Ads", id, label, "landing page", pathOf(h)));
  }
  const today = iso(now), out: any[] = [];
  for (const f of found.values()) {
    const old = prev.find(p => p.id === f.id), n = f.ads.size, plat = f.platform === "linkedin" ? "LinkedIn" : "Google";
    // ads sharing a headline read as one line: "View Our 2026 Healthcare Real Estate Outlook (4 ads; headline, intro text, landing page)"
    const by = new Map<string, { n: number; where: Set<string> }>();
    for (const a of f.ads.values()) { const g = by.get(a.label) || { n: 0, where: new Set<string>() }; g.n++; a.where.forEach((w: string) => g.where.add(w)); by.set(a.label, g); }
    const lines = [...by.entries()].map(([l, g]) => `${l} (${g.n > 1 ? `${g.n} ads; ` : ""}${[...g.where].slice(0, 4).join(", ")})`);
    out.push({ id: f.id, src: "auto", kind: "messaging", area: f.area, start: old && old.status === "open" ? old.start : today, end: "", status: "open", exec: false,
      title: `${n} ${plat} ad${n === 1 ? " still says" : "s still say"} "${f.term}"`,
      detail: `${n === 1 ? "This running ad mentions" : "These running ads mention"} ${f.why}: ${lines.slice(0, 8).join("; ")}${lines.length > 8 ? `; plus ${lines.length - 8} more` : ""}.`,
      action: `${f.fix}, then swap the ad${n === 1 ? "" : "s"} in ${plat} Ads.` });
  }
  // dated wording that's gone now (ads changed or stopped running) stays on the list as resolved
  for (const p of prev) if (p.kind === "messaging" && !found.has(p.id)) out.push({ ...p, status: "resolved", end: p.end || today });
  return out;
}

export async function runCheck(store: any) {
  // Yesterday only counts once its data has had time to arrive (after 9 AM Central); before that the check stops a day earlier.
  const now = new Date(), t0 = Date.UTC(now.getUTCFullYear(), now.getUTCMonth(), now.getUTCDate()), today = new Date(now.getUTCHours() >= 15 ? t0 : t0 - DAY);
  const from = new Date(today.getTime() - 60 * DAY);
  const flags: any[] = []; const errors: string[] = [];
  for (const [p, area] of [["linkedin", "LinkedIn Ads"], ["google_ads", "Google Ads"]] as const) {
    try {
      const imp = await daily(p, iso(from), iso(new Date(t0))); if (!imp) { errors.push("no Windsor key"); continue; }
      for (const r of stops(imp, from, today)) {
        const name = p === "linkedin" ? "LinkedIn" : "Google";
        flags.push({ id: `${p}-stop-${r.start}`, src: "auto", area, start: r.start, end: r.end, status: r.open ? "open" : "resolved",
          title: r.open ? `${name} ads stopped delivering on ${fmt(r.start)}` : `${name} ads didn't deliver ${r.n === 1 ? `on ${fmt(r.start)}` : `${fmt(r.start)} to ${fmt(r.end)} (${r.n} days)`}`,
          detail: r.open ? `No ${name} impressions since ${fmt(r.start)}. Check the ad account for a billing hold, a payment problem or a review.` : `No ${name} impressions for ${r.n} day${r.n === 1 ? "" : "s"}; delivery picked up again after ${fmt(r.end)}.` });
      }
      // Same day: after 1 PM Central, a platform that delivered yesterday (and on most of the week before) but shows nothing
      // so far today is flagged right away. It clears on the next hourly run if impressions show up.
      const td = iso(new Date(t0)), yd = iso(new Date(t0 - DAY));
      if (now.getUTCHours() >= 19 && !(imp[td] > 0) && imp[yd] > 0 && !flags.some(f => f.area === area && f.status === "open")) {
        const wk = Array.from({ length: 7 }, (_, k) => iso(new Date(t0 - (k + 1) * DAY))).filter(d => imp[d] > 0).length;
        const name = p === "linkedin" ? "LinkedIn" : "Google";
        if (wk >= 5) flags.push({ id: `${p}-stop-${td}`, src: "auto", area, start: td, end: "", status: "open", title: `No ${name} impressions so far today`,
          detail: `${name} ads delivered yesterday but have no impressions today as of ${now.toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit", timeZone: "America/Chicago" })} Central. Check the ad account for a billing hold, a payment problem or a review. This clears on its own if delivery shows up in the next hourly check.` });
      }
    } catch (e: any) { errors.push(String(e?.message || e)); }
  }
  const prev: any = await store.get("auto", { type: "json" }).catch(() => null);
  // dated ad wording: once a day (the text doesn't change often), otherwise carry the last result
  const prevMsg = ((prev && prev.flags) || []).filter((f: any) => f.kind === "messaging");
  let msg = prevMsg, msgAt = prev && prev.msgAt || 0;
  if (Date.now() - msgAt > 20 * 3600 * 1000) { try { msg = await messagingCheck(prevMsg); msgAt = Date.now(); } catch (e: any) { errors.push(`messaging: ${e?.message || e}`); } }
  // keep delivery flags found earlier that have aged out of the 60-day window
  const keep = ((prev && prev.flags) || []).filter((f: any) => f.kind !== "messaging" && !flags.some(x => x.id === f.id) && f.start < iso(from));
  const data = { at: Date.now(), msgAt, flags: [...flags, ...keep, ...msg], errors };
  if (!errors.length || flags.length) await store.setJSON("auto", data);
  console.log(`flags check: ${flags.length} found${errors.length ? `, errors: ${errors.join("; ")}` : ""}`);
  return data;
}

