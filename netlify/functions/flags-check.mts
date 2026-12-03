import type { Config } from "@netlify/functions";
import { flagStore, runCheck } from "../lib/flags-common.mts";

/* Runs the red flag delivery check every hour, so a stopped ad account shows on the dashboard the same day
   even if nobody opens it. See flags.mts. */
export default async () => { await runCheck(flagStore()); };

export const config: Config = { schedule: "7 * * * *" };
