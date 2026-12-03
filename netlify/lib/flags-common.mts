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
  // keep flags found earlier that have aged out of the 60-day window
  const keep = ((prev && prev.flags) || []).filter((f: any) => !flags.some(x => x.id === f.id) && f.start < iso(from));
  const data = { at: Date.now(), flags: [...flags, ...keep], errors };
  if (!errors.length || flags.length) await store.setJSON("auto", data);
  console.log(`flags check: ${flags.length} found${errors.length ? `, errors: ${errors.join("; ")}` : ""}`);
  return data;
}

