import type { Config } from "@netlify/functions";
import { flagStore, runCheck } from "../lib/flags-common.mts";

/* Runs the red flag delivery check every 3 hours, so a stopped ad account shows on the dashboard within a few hours
   even if nobody opens it. See flags.mts. */
export default async () => { await runCheck(flagStore()); };

export const config: Config = { schedule: "17 */3 * * *" };
