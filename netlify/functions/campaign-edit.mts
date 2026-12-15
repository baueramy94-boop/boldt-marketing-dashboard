import type { Config, Context } from "@netlify/functions";
import { claudeConn, claudeErr, MODELS } from "../lib/blog-common.mts";

/*
 * "Request an edit" on a campaign's ad review page (public/campaigns/<campaign>/ads.html).
 * The page POSTs one ad's current wording and the reviewer's typed request:
 *   { c, id, request, ad: { label, direction, kind, image: [{ role, text }], intro_a, intro_b, head_a, head_b } }
 * Claude rewrites the wording under the campaign's copy rules and this returns
 *   { ok, ad: { image: [text], intro_a, intro_b, head_a, head_b }, note }
 * with the same number of image blocks in the same order. Nothing is saved here: the page applies the wording,
 * re-fits the ad and saves it through /api/campaigns, so Undo and the review state stay in one place.
 * Wording only. Photos, layout, colors, the logo and the button are not changed here.
 * Same Claude connection as Ask and Generate Blog (claudeConn in ../lib/blog-common.mts). The edge gate has already checked the site password.
 */

const json = (o: unknown, status = 200) =>
  new Response(JSON.stringify(o), { status, headers: { "content-type": "application/json", "cache-control": "no-store" } });
const CAMP = /^[a-z0-9-]{2,40}$/;
const ID = /^[A-Za-z0-9_-]{2,100}$/;
const cut = (v: unknown, n: number) => String(v ?? "").slice(0, n);
const MAX_BLOCKS = 40, MAX_BLOCK = 600, MAX_REQ = 600;

/* What each campaign is, what Boldt may and may not say, and how it should sound. Add a campaign here to give it its own rules. */
const CAMPAIGN_RULES: Record<string, string> = {
  "sl-transition": `Campaign: LinkedIn awareness ads from Boldt Real Estate for independent senior living owner-operators (1 to 15 communities) who are nearing retirement or succession and don't know Boldt yet.
Message: "We help you plan your senior living transition. Then we do it." Boldt is to an owner's senior living real estate what a financial advisor is to their investments, with one difference: once the plan is set, Boldt carries it out.
What Boldt does (the only Boldt facts you may use): helps owners think through a transition years ahead; buys the senior living community directly as one buyer, with no broad auction; identifies an established operating partner before closing so care continues for residents and staff; the owner can keep a share of the real estate by rolling a portion of their equity; conversations are confidential and there is no obligation.
Supporting line that may appear under a headline, never in place of one: "You've built something special. Don't leave its future to chance."
Rules for this campaign:
- Every on-image headline must say "senior living" and make clear what the ad is about (real estate, succession, transition or selling), unless the reviewer explicitly asks to drop it.
- Never call Boldt an advisor, a consultant, a broker or a financial advisor. Comparing Boldt to the owner's CPA, attorney or financial advisor is fine.
- Tax wording stays hedged: "may", "potentially", "opportunity to". Never promise or imply a guaranteed tax result, price, return, timeline or closing, and never promise that employees keep their jobs.
- The five-year transition guide is mentioned only in retargeting ads. Do not add it to an awareness ad.`,
};
CAMPAIGN_RULES["outlook-2027"] = `Campaign: LinkedIn ads from Boldt Real Estate for the 2027 Healthcare Real Estate Outlook (a free PDF). Audience: real estate, facilities, construction, finance and strategy leaders at U.S. health systems. Awareness ads offer the outlook; retargeting ads offer the download or a conversation with Boldt's team.
Facts you may use, exactly as written (each is from the outlook; keep forecasts labeled as forecasts): outpatient volumes forecast to grow 20% from 2026 to 2036, inpatient discharges 7%, population growth alone about 14%; service-line outpatient growth: cardiovascular 29%, neurosciences 27%, behavioral health 22%, cancer 20%, orthopedics 17%, women's health 9%; MOB vacancy 9.7% in Q3 2026, the third straight quarterly decline; 264,000 sq. ft. of new MOB space completed in Q3 2026, just over 1 million a year earlier, 2 million to 3 million a quarter on average over the past decade; MOB investment sales $14.8 billion over the trailing four quarters, up 58%; federal funds target 3.75% to 4.00%, held on October 28, 2026; contractor bid prices forecast to rise 3.1% to 4.2% in 2027, against a 2% to 3% norm before 2020; Medicare outpatient payment update 2.3% for 2027; 637 services leave the inpatient-only list and 619 procedures join the ASC covered list; Boldt Real Estate develops, finances and owns healthcare facilities with health system partners, $2.5B+ healthcare real estate developed, $6.5B+ healthcare construction completed, 135+ years, 100% employee-owned.
Rules for this campaign:
- Never change a number, date or source. Never add a figure that is not in the list above.
- Headlines state a fact or a point of view. Do not turn an awareness ad into a request for a meeting.
- Healthcare only. Never mention senior living.
- Keep headlines high level and about real estate (demand, space, supply, capital, cost). The goal of every awareness ad is a download of the outlook. Do not narrow an ad to a single service line or a detailed reimbursement rule.
- Ads with ids starting "P-" follow the 2026 outlook ad layouts: plain text with one key phrase in <em>...</em>, which is set bold in yellow (bold navy on the light ad). Never italic. Keep one key phrase per headline. The data-led (O-) and retargeting (RT-) ads use the same rule: each headline has exactly one key phrase in <em>...</em>, set bold in yellow, never italic. P- ads: their headline A is "View Our 2027 Healthcare Real Estate Outlook" and their intro text may end with one emoji and an arrow, as in 2026.
- No semicolons.`;

const GENERAL_RULES = `Campaign: LinkedIn ads from Boldt Real Estate. Use only facts that are already in the ad.`;

const SYSTEM = (rules: string) => `You edit the wording of one LinkedIn ad for Boldt Real Estate. A reviewer on the marketing team typed a change request. Apply it and return the ad's full wording.

${rules}

How to edit:
- Change only what the request asks for. Copy every other block and field back exactly as given, character for character.
- Do not add facts, numbers, names, claims or offers that are not in the current ad or the campaign notes above.
- Plain, warm, direct American English, written to the reader as "you". Short sentences. No em dashes or en dashes. No exclamation points unless the reviewer asks. Avoid: seamless, journey, unlock, leverage, navigate, elevate, robust, holistic, game-changer, "it's not just X, it's Y".
- If the request conflicts with a rule above, apply the parts that don't conflict, leave the rest unchanged, and say why in the note.
- If the request is about something other than wording (a different photo, layout, color, logo, button or a brand-new ad), change nothing and say in the note that design changes need a new version from Amy.

The ad has two parts.
1. image: the text blocks on the picture, in order, each with a role. Return the same number of blocks in the same order, never empty.
   - Every block sits in a fixed spot in the design (a headline, a table row, a card). Never drop, merge, split or reorder blocks. When the reviewer wants the ad shorter, less wordy or less text heavy, tighten the wording inside the blocks they mean and leave the count alone.
   - Keep each block within about 15 percent of its current length unless the reviewer asks for shorter or longer. The picture has fixed space, so shorter is safer than longer. Card titles and column labels stay under about 22 characters.
   - Blocks may contain only these marks: <em>...</em> around the phrase set in italics, <br> for a line break, and <span class="nw">...</span> around words that must stay on one line. Keep the marks that are there when they still make sense. No other HTML and no Markdown.
2. LinkedIn fields, plain text only. intro_a and intro_b are two test versions of the intro text: 210 characters or fewer each, and they should stay different from each other. head_a and head_b are two test versions of the headline: 7 or more words, speak to "you" or "your", do not include the word Boldt, 70 characters or fewer.

note: one short plain sentence for the reviewer saying what you changed, or why nothing changed.

Call the save_ad tool once. Do not write anything else.`;

const TOOL = {
  name: "save_ad",
  description: "Save the ad's wording after applying the reviewer's request.",
  input_schema: {
    type: "object",
    properties: {
      image: { type: "array", items: { type: "string" }, description: "The on-image text blocks, same count and order as given." },
      intro_a: { type: "string" }, intro_b: { type: "string" }, head_a: { type: "string" }, head_b: { type: "string" },
      note: { type: "string", description: "One short sentence for the reviewer." },
    },
    required: ["image", "intro_a", "intro_b", "head_a", "head_b", "note"],
  },
};

const dash = (v: string) => v.replace(/\s*[—–]\s*/g, ", ");
/* The page allows only <em>, <br> and <span class="nw">, and checks again before it shows anything. */
const code = (v: string) => v.replace(/<(script|style)\b[\s\S]*?<\/\1\s*>/gi, "");
const marks = (v: string) => dash(code(v)).replace(/<(?!\/?em>|br\s*\/?>|span class=["']nw["']>|\/span>)[^>]*>/gi, "").replace(/\s+/g, " ").trim();
const text = (v: string) => dash(code(v)).replace(/<[^>]*>/g, "").replace(/\s+/g, " ").trim();

export default async (req: Request, context: Context) => {
  if (req.method !== "POST") return json({ ok: false, error: "method not allowed" }, 405);
  const b: any = await req.json().catch(() => ({}));
  const c = String(b.c || ""), id = String(b.id || ""), request = cut(b.request, MAX_REQ).trim();
  const ad = b.ad || {};
  const image: { role: string; text: string }[] = Array.isArray(ad.image)
    ? ad.image.slice(0, MAX_BLOCKS).map((x: any) => ({ role: cut(x?.role, 60), text: cut(x?.text, MAX_BLOCK) })) : [];
  if (!CAMP.test(c) || !ID.test(id) || !request || !image.length || image.some((x) => !x.text.trim())) return json({ ok: false, error: "Type the change you want, then try again." }, 400);
  const cur = { intro_a: cut(ad.intro_a, 700), intro_b: cut(ad.intro_b, 700), head_a: cut(ad.head_a, 200), head_b: cut(ad.head_b, 200) };
  const user = decodeURIComponent(context.cookies.get("bmd_user") || "") || "someone";

  const conn = claudeConn();
  if (!conn) return json({ ok: false, error: "AI editing isn't set up for the dashboard yet." }, 503);
  const client = conn.client;
  const content = `AD: ${cut(ad.label, 80)} (${cut(ad.direction, 40)} design, ${ad.kind === "retargeting" ? (c === "sl-transition" ? "retargeting ad that offers the five-year transition guide" : "retargeting ad") : "awareness ad"})

CURRENT WORDING (JSON):
${JSON.stringify({ image: image.map((x, i) => ({ block: i + 1, role: x.role, length: x.text.replace(/<[^>]*>/g, "").length, text: x.text })), ...cur })}

CHANGE REQUEST (from ${user}): ${request}

Return exactly ${image.length} image blocks, in the order above.`;

  let out: any = null, lastErr: any = null, used = "", shape = false;
  for (const model of MODELS()) {
    try {
      const res: any = await client.messages.create({ model, max_tokens: 2500, system: SYSTEM(CAMPAIGN_RULES[c] || GENERAL_RULES), tools: [TOOL as any], tool_choice: { type: "tool", name: "save_ad" } as any, messages: [{ role: "user", content }] });
      const t = (res.content || []).find((x: any) => x.type === "tool_use");
      if (t && t.input && Array.isArray(t.input.image) && t.input.image.length === image.length) { out = t.input; used = model; break; }
      shape = true; lastErr = new Error(`wording came back with ${Array.isArray(t?.input?.image) ? t.input.image.length : "no"} image blocks, expected ${image.length} (stop: ${res.stop_reason})`);
    } catch (e) { lastErr = e; shape = false; }
  }
  if (!out) {
    console.log(`campaign-edit failed c=${c} id=${id} via=${conn.via}: ${claudeErr(lastErr)}`);
    return json({ ok: false, error: shape
      ? "That request would add or remove a line of text, and each line has a fixed spot in the design. Try asking for shorter wording, or name the line to change."
      : "That edit couldn't be applied. Try again in a minute." }, 502);
  }
  const next = {
    image: image.map((x, i) => marks(cut(out.image[i], MAX_BLOCK)) || x.text),
    intro_a: text(cut(out.intro_a, 700)) || cur.intro_a, intro_b: text(cut(out.intro_b, 700)) || cur.intro_b,
    head_a: text(cut(out.head_a, 200)) || cur.head_a, head_b: text(cut(out.head_b, 200)) || cur.head_b,
  };
  console.log(`campaign-edit done c=${c} id=${id} model=${used} via=${conn.via} by=${user}`);
  return json({ ok: true, ad: next, note: text(cut(out.note, 300)) });
};

export const config: Config = { path: "/api/campaign-edit", method: ["POST"] };
