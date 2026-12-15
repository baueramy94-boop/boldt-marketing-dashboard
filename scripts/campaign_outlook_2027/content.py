# Campaign plan content for the 2027 Healthcare Real Estate Outlook campaign.
LP = "https://www.boldthealthcarerealestate.com/lp-2027-healthcare-real-estate-outlook/"
CAMPAIGN = "2027 Healthcare Real Estate Outlook"
LAUNCH = "Tuesday, January 12, 2027"

# ---------------------------------------------------------------- 2026 results (Windsor LinkedIn Ads, Jan 1 to Dec 14, 2026)
Y26 = dict(spend=24891, impr=322852, clicks=5194, conv=44,
           img=dict(spend=6523, impr=303384, clicks=5135, ctr=1.69, cpc=1.27, conv=32, cpconv=204),
           doc=dict(spend=13859, impr=16706, clicks=44, ctr=0.26, conv=11, leads=13),
           msg=dict(spend=3491, sends=1736, clicks=13, conv=0))
ANGLES26 = [("Market timing (cap rates)", 77603, 2.07, 9, 234), ("Standardized design", 75327, 1.79, 5, 319),
            ("Outpatient demand", 85263, 1.53, 18, 92), ("Capital structures", 65191, 1.35, 0, None)]
MONTHS26 = [("Jan", 36956, 1.58), ("Feb", 91467, 1.69), ("Mar", 26397, 1.40), ("Apr", 18564, 1.33), ("May", 14456, 1.39), ("Jun", 11715, 1.84),
            ("Jul", 10429, 2.40), ("Aug", 10296, 2.19), ("Sep", 18517, 1.52), ("Oct", 40584, 1.81), ("Nov", 20671, 1.95), ("Dec*", 3332, 2.31)]
SPEND26 = [("Image ads", 6523, 32), ("Document ad", 13859, 11), ("Message ads", 3491, 0), ("Other document tests", 1018, 1)]

FINDINGS = [
 ("Image ads did the work.",
  "303,384 impressions, 5,135 clicks, 1.69% CTR and $1.27 per click. They earned 32 of the 44 LinkedIn conversions at $204 each, on 26% of the spend.",
  "Image ads are the core of 2027: 13 ads and 48% of the budget."),
 ("One document ad took 56% of the budget.",
  "The gated outlook document ran to cold audiences: $13,859, 16,706 impressions, 0.26% CTR, 11 conversions. It also produced all 13 named outlook leads in HubSpot, with titles such as VP of real estate, CFO and chief facilities officer.",
  "Keep the format for its lead quality, run it to warm audiences only, and cap it at $7,500."),
 ("Message ads produced nothing.",
  "$3,491 for 1,736 sends, 13 clicks and no conversions in January and February.",
  "No message ads in 2027."),
 ("Demand converted best. Capital structures trailed.",
  "Outpatient demand ads drew 18 conversions at $92 each. Market-timing ads had the highest CTR at 2.07%. Capital-structure ads ran 1.35% with no conversions.",
  "Five of the 11 awareness ads lead with demand or supply. Capital ads lead with the outcome for the health system."),
 ("Copy length made no difference.",
  "Long and short intro text ran on matched images in January and February: 1.71% against 1.75% CTR across 116,474 impressions. Every 2026 ad used the same headline, so headlines were never tested.",
  "2027 tests headlines: a finding from the outlook (A) against the outlook's name (B)."),
 ("The outlook kept working all year.",
  "Image ad CTR stayed between 1.33% and 2.40% every month. October was the second-biggest month, with 40,584 impressions and 7 conversions.",
  "Run January to December with a second push in October. Refresh ads when frequency passes about 4 a month, not on a calendar."),
 ("Clicks went to a page with no form.",
  "The image ads sent 5,135 clicks to an ungated blog post. The only outlook form fills in HubSpot came from the LinkedIn document ad.",
  "A new landing page shows the summary and charts and asks for the download with a short form above the fold."),
]

# ---------------------------------------------------------------- audiences
AUDIENCE = [
 ("Awareness (cold)", "U.S. health systems and hospital companies, 500+ employees. Job functions: real estate, facilities, construction, finance and strategy. Seniority: director and above. Exclude clinical functions, Boldt employees and senior living operators."),
 ("Target accounts", "The health systems in HubSpot (the Business Development portal) as a matched company list, layered on the same job functions."),
 ("Retargeting (warm)", "Landing page and site visitors (90 days), people who engaged with the 2027 awareness ads (90 days), and the 13 people who downloaded the 2026 outlook through LinkedIn. Exclude anyone who has submitted a 2027 outlook form."),
 ("Email", "HubSpot healthcare contacts with marketing email consent. No senior living lists. Boldt employees excluded."),
]

# ---------------------------------------------------------------- channel plan
CHANNELS = [
 ("LinkedIn image ads, awareness", "Reach and first clicks", "11 single-image ads (O-01 to O-11)", "Awareness (cold) and target accounts", 12000, "Jan 12 to Dec 31, push in Jan to Mar and Oct"),
 ("LinkedIn document ad", "Named leads", "The designed outlook PDF with a lead form", "Retargeting (warm)", 7500, "Jan 26 to Dec 31"),
 ("LinkedIn image ads, retargeting", "Form fills and conversations", "RT-1 (download) and RT-2 (talk with our team)", "Retargeting (warm)", 3000, "Jan 26 to Dec 31"),
 ("Google search", "Catch people searching for an outlook", "One ad group in the healthcare development campaign", "Search terms listed in the plan", 2400, "Jan 12 to Dec 31"),
 ("Landing page", "Converts every click", "Summary, three charts, form for the PDF", "All channels", 0, "Live by Jan 8"),
 ("HubSpot email", "Reach known contacts", "Three emails", "Email list", 0, "Jan 12, Feb 9, Mar 9"),
 ("Sales follow-up", "Turn readers into conversations", "Two emails for Chris White to approve", "2026 outlook leads and engaged accounts", 0, "Jan 13 and Jan 27"),
 ("LinkedIn organic", "Extend reach at no cost", "Six company page posts, one per section", "Followers, shared by the sales team", 0, "Weekly, Jan 12 to Feb 16"),
]

# ---------------------------------------------------------------- tests
TESTS = [
 ("Headline A against headline B", "Two awareness campaigns with the same 11 images and the same budget. A uses each ad's finding as the headline. B uses \"Get the 2027 Healthcare Real Estate Outlook for your team\" on every ad, close to the 2026 headline.", "Call a winner at 10,000 impressions per ad. Move the budget to the winner and keep testing new A headlines."),
 ("Angle", "Demand (O-01, O-02), supply (O-03, O-04, O-10), cost (O-05, O-06), capital (O-07, O-08), policy (O-09) and priorities (O-11).", "Compare CTR and cost per conversion by angle monthly. Retire the weakest two ads at the first refresh."),
 ("Question on the image", "O-10 is the only ad with a question on the image. 2026 had too few question impressions to judge.", "Directional until it passes 10,000 impressions."),
 ("Document ad against image retargeting", "Both run to the same warm audience. The document ad asks for the form inside LinkedIn. RT-1 sends people to the landing page form.", "Compare cost per named lead after 60 days and shift the retargeting budget to the cheaper one."),
]

# ---------------------------------------------------------------- budget (proposal, same total as 2026)
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
BUDGET = {
 "LinkedIn image ads, awareness": [1800, 2000, 1500, 1000, 700, 700, 600, 600, 700, 1400, 700, 300],
 "LinkedIn document ad": [400, 1000, 1000, 800, 600, 600, 500, 500, 500, 800, 500, 300],
 "LinkedIn image ads, retargeting": [150, 350, 350, 300, 250, 250, 200, 200, 200, 350, 250, 150],
 "Google search": [200] * 12,
}

# ---------------------------------------------------------------- KPIs
KPIS = [
 ("Image ad CTR", "1.69%", "1.8% or higher"),
 ("Image ad cost per click", "$1.27", "$1.40 or less"),
 ("LinkedIn conversions (MQL CAPI), all outlook ads", "44", "55"),
 ("Cost per LinkedIn conversion, image ads", "$204", "$180 or less"),
 ("Named leads from outlook forms (LinkedIn and landing page)", "13", "40"),
 ("Cost per named lead, document ad", "About $1,066", "$500 or less"),
 ("Landing page visit to form fill", "No form in 2026", "3%"),
 ("Outlook spend", "$24,891", "$24,900"),
]

# ---------------------------------------------------------------- calendar
CALENDAR = [
 ("Dec 15 to Jan 8", "Build", "Final designed PDF from Boldt. Landing page built in HubSpot from the HTML, form connected, PDF in File Manager. LinkedIn campaigns, lead form and audiences set up. Emails built and tested. UTMs checked."),
 ("Jan 12", "Launch", "Awareness campaigns A and B go live. Email 1 sends at 9:30 a.m. CT. Organic post 1. Google ad group live."),
 ("Jan 13", "Sales", "Chris White sends follow-up 1 to the 13 people who downloaded the 2026 outlook and to the most engaged accounts."),
 ("Jan 19 to Feb 16", "Organic", "Organic posts 2 to 6, one each Tuesday."),
 ("Jan 26", "Retargeting", "Document ad and retargeting image ads start once the warm audience passes 300 members. Sales follow-up 2."),
 ("Feb 9", "Email", "Email 2 to contacts who have not downloaded."),
 ("Feb 23", "Test read", "First read of headline A against B. Move budget if a winner has 10,000 impressions per ad."),
 ("Mar 9", "Email", "Email 3 to everyone who downloaded."),
 ("Apr 13", "Refresh", "Retire the two weakest awareness ads by CTR and cost per conversion. Compare document ad and RT-1 cost per lead."),
 ("Jul 13", "Midyear", "Midyear review in the monthly report. Drop or rewrite any ad whose figure has been replaced by newer data."),
 ("Oct 5", "Second push", "Awareness budget up for October, as in 2026."),
 ("Dec 14", "Close", "Year-end results go into the 2028 outlook campaign."),
]

# ---------------------------------------------------------------- emails
EMAILS = [
 dict(n="Email 1: launch", send="Tue, Jan 12, 2027, 9:30 a.m. CT", to="HubSpot healthcare contacts with email consent",
  subj_a="The 2027 Healthcare Real Estate Outlook is here", subj_b="MOB vacancy is 9.7%. What it means for your 2027 projects",
  pre="Outpatient demand, new supply, capital, bid prices and Medicare's 2027 rule in one read.",
  body=["Our 2027 Healthcare Real Estate Outlook is ready.",
        "Three readings from it:",
        "• Outpatient volumes are forecast to grow 20% by 2036, against 7% for inpatient discharges.",
        "• Developers completed 264,000 sq. ft. of medical outpatient space in Q3 2026. A year earlier it was just over 1 million.",
        "• Contractor bid prices are forecast to rise 3.1% to 4.2% in 2027. Medicare's outpatient payment update is 2.3%.",
        "The outlook follows those numbers through to four priorities for 2027, from service-line economics to delivery.",
        "[Button] Download the outlook",
        "To talk through an outpatient development or capital strategy, reply to this email or contact Chris White, Business Development Manager, at chris.white@boldt.com."],
  cta="Download the outlook"),
 dict(n="Email 2: Medicare and site of care", send="Tue, Feb 9, 2027, 9:30 a.m. CT", to="Email 1 recipients who have not downloaded",
  subj_a="Medicare's 2027 rule and your outpatient space", subj_b="637 services leave the inpatient-only list in 2027",
  pre="More procedures can move. Payment for many of them falls.",
  body=["CMS finalized its 2027 outpatient and ASC payment rule on November 4.",
        "637 services leave the inpatient-only list, and 619 procedures join the ASC covered list. Payment rises 2.3%, and the ASC weight scalar drops from 0.872 to 0.814, so many common ASC procedures will be paid less than in 2026.",
        "Section 4 of the 2027 Healthcare Real Estate Outlook shows what the rule changes for an outpatient facility's feasibility study.",
        "[Button] Read section 4"],
  cta="Read section 4"),
 dict(n="Email 3: four priorities", send="Tue, Mar 9, 2027, 9:30 a.m. CT", to="Everyone who downloaded the 2027 outlook (landing page and LinkedIn forms)",
  subj_a="Four questions before your next outpatient project", subj_b="Who should be at the table for your 2027 project",
  pre="Service lines, space, capital and delivery, with the people each one needs.",
  body=["Thanks for reading the 2027 Healthcare Real Estate Outlook.",
        "It ends with four priorities. Each one starts with a question:",
        "Which services are growing in this submarket, and what will they be paid in 2027? Can existing space or a conversion meet the need? Do we want to own this building, and when? Are site, design, approvals, equipment and procurement connected before the opening date is fixed?",
        "Boldt Real Estate develops, finances and owns healthcare facilities with health system partners, with development, capital and construction on one team.",
        "[Button] Talk with Chris White about your 2027 projects"],
  cta="Talk about your 2027 projects"),
]

SALES = [
 dict(n="Sales follow-up 1", send="Wed, Jan 13, 2027", to="The 13 people who downloaded the 2026 outlook through LinkedIn, plus contacts at the most engaged accounts",
  subj="The 2027 outlook is out",
  body=["Hi {first name},",
        "You downloaded our healthcare real estate outlook last year, so I wanted you to have the 2027 edition first: [link].",
        "Two things in it may matter for {company}: medical outpatient vacancy is down to 9.7%, and contractor bids are forecast to rise faster than Medicare's 2.3% outpatient update.",
        "If you're weighing an outpatient project or a capital decision this year, I'd be glad to talk it through.",
        "Chris"]),
 dict(n="Sales follow-up 2", send="Tue, Jan 26, 2027", to="Follow-up 1 recipients who opened but did not reply",
  subj="Lease, convert or build",
  body=["Hi {first name},",
        "The 2027 outlook compares three ways to add outpatient space: lease existing medical space, convert another building or build. With MOB vacancy at 9.7%, well-located space to lease is getting harder to find. The comparison is on page [x].",
        "Happy to walk through how it applies to {company}'s plans. Would 20 minutes in the next few weeks work?",
        "Chris"]),
]

POSTS = [
 ("Jan 12", "Launch", "Our 2027 Healthcare Real Estate Outlook is out.\n\nOutpatient demand is strong and medical space is tight. Vacancy in medical outpatient buildings fell to 9.7% in Q3 2026, and developers completed 264,000 sq. ft. in the quarter, against a 10-year average of 2 million to 3 million.\n\nThe outlook follows the chain of decisions from demand and space to capital, delivery and policy, and ends with four priorities for 2027.\n\nDownload it: [link]", "O-04"),
 ("Jan 19", "Demand", "A 10-year forecast puts outpatient growth at 20% and inpatient at 7%. Population growth alone would lift both about 14%.\n\nThe growth is uneven. Cardiovascular leads at 29%, then neurosciences at 27% and behavioral health at 22%. Orthopedics and women's health grow in outpatient settings while their inpatient volumes decline.\n\nSection 1 of our 2027 outlook: [link]", "O-02"),
 ("Jan 26", "Capital", "Investors put $14.8 billion into medical outpatient buildings over the trailing four quarters, up 58%. The average cap rate rose 12 basis points to 7.15%.\n\nStrong sales don't make any one health system project cheaper to finance. The Fed held at 3.75% to 4.00% on October 28, and two members voted for another increase.\n\nSection 2 compares the capital paths open to health systems: [link]", "O-08"),
 ("Feb 2", "Delivery", "Contractor bid prices are forecast to rise 3.1% to 4.2% in 2027, slower than 2026 and above the 2% to 3% that was normal before 2020. Shortages of electricians, mechanical contractors and pipefitters are part of the reason.\n\nA late site decision delays entitlements. Deferred procurement exposes the budget to price increases and long lead times.\n\nSection 3 lists what to settle early: [link]", "O-06"),
 ("Feb 9", "Policy", "On November 4, CMS finalized its 2027 outpatient and ASC rule. 637 services leave the inpatient-only list and 619 procedures join the ASC covered list. Payment rises 2.3%.\n\nOne legal analysis found all ten of the most frequently performed ASC procedures will be paid less in 2027 than in 2026. Case mix decides what a facility earns.\n\nSection 4 of the outlook: [link]", "O-09"),
 ("Feb 16", "Priorities", "Four priorities for health systems planning outpatient projects in 2027:\n\nStart with service-line economics. Compare every space option. Choose the capital structure deliberately. Bring delivery expertise forward.\n\nEach works best when clinical leadership, finance, strategy, facilities and operations agree on success before development begins. The outlook lists the questions and who belongs at the table: [link]", "O-11"),
]

GOOGLE = dict(
 where="New ad group \"2027 Healthcare Real Estate Outlook\" in the existing healthcare development search campaign. Final URL: the landing page.",
 keywords=["\"healthcare real estate outlook\"", "\"healthcare real estate outlook 2027\"", "\"medical office building outlook\"", "\"mob market outlook\"", "\"medical outpatient building market 2027\"", "\"healthcare real estate trends 2027\"", "\"outpatient real estate trends\"", "\"healthcare construction outlook 2027\""],
 negatives=["jobs", "salary", "career", "for lease", "for sale", "listing", "software", "course", "certification", "practice start up", "senior living", "apartment"],
 headlines=["2027 Healthcare RE Outlook", "MOB Vacancy Fell to 9.7%", "Outpatient Volumes Up 20%", "Medicare 2027 Rule Explained", "Bid Prices Up 3.1% to 4.2%", "Four Priorities for 2027", "Free Outlook Download", "Market Data Through Q3 2026", "Lease, Convert or Build?", "For Health System Leaders", "Boldt Real Estate Outlook", "Capital, Cost and Policy"],
 descriptions=["Outpatient demand, MOB supply, capital, bid prices and Medicare's 2027 rule in one read.",
               "MOB vacancy is 9.7% and new supply is far below average. See what it means for 2027.",
               "Four priorities for health systems planning outpatient projects in 2027. Download the PDF.",
               "Market data through Q3 2026 and policy through Nov. 16, 2026, with 11 cited sources."],
)

NAMING = [
 ("LinkedIn campaign group", "Awareness | Healthcare | 2027 Healthcare Real Estate Outlook"),
 ("LinkedIn campaigns", "2027 HRE Outlook | Static | Headline A and 2027 HRE Outlook | Static | Headline B"),
 ("LinkedIn retargeting group", "Retargeting | Healthcare | 2027 Healthcare Real Estate Outlook, with campaigns Document Ad | Lead Gen and Static | Retargeting"),
 ("HubSpot campaign", "2027 Healthcare Real Estate Outlook (add the landing page, form, emails, LinkedIn ads and social posts)"),
 ("UTM: LinkedIn ads", "utm_source=linkedin&utm_medium=paid_social&utm_campaign=2027-hre-outlook&utm_content=<ad id>-<a or b>"),
 ("UTM: email", "utm_source=hubspot&utm_medium=email&utm_campaign=2027-hre-outlook&utm_content=e1, e2, e3"),
 ("UTM: organic", "utm_source=linkedin&utm_medium=social&utm_campaign=2027-hre-outlook&utm_content=post1 to post6"),
 ("UTM: Google", "utm_source=google&utm_medium=cpc&utm_campaign=2027-hre-outlook"),
 ("Dashboard", "Names include \"Healthcare\", so the Campaign Map files them under Healthcare. Check the Campaign Map tab after the first daily update."),
]

OPEN_ITEMS = [
 "Send the final designed PDF. The document ad, landing page form and emails link to it.",
 "Approve the budget split ($24,900, the same as 2026) or give a different total.",
 "Chris White to approve or rewrite the two sales follow-up emails. They go out under his name.",
 "Confirm the three photos outside Boldt Real Estate's own developments can run in ads: Bay Area Medical Center (exterior and atrium) and the Advocate exam room. The Baptist Medical Group building is a Boldt Real Estate project.",
 "Confirm the landing page address (/lp-2027-healthcare-real-estate-outlook/) and build it in HubSpot from the HTML file.",
 "Confirm whether the 2026 outlook blog post should point to the 2027 landing page.",
]

SOURCES = [
 ("Vizient. 2026 Impact of Change forecast (June 30, 2026).", "https://www.vizient.com/newsroom/news-releases/vizient-forecasts-20-growth-in-outpatient-care-7-inpatient-care"),
 ("CBRE. Q3 2026 U.S. Medical Outpatient Buildings Market Report (Nov. 5, 2026).", "https://www.cbre.com/insights/figures/q3-2026-us-medical-outpatient-buildings-market-report"),
 ("Federal Reserve. FOMC statement (Oct. 28, 2026), following the Sept. 16, 2026 increase.", "https://www.federalreserve.gov/newsevents/pressreleases/monetary20261028a.htm"),
 ("JLL. 2027 U.S. Construction Perspective (Nov. 12, 2026).", "https://www.jll.com/en-us/insights/2026-us-construction-perspective"),
 ("CMS. CY 2027 OPPS/ASC Final Rule fact sheet (Nov. 4, 2026).", "https://www.cms.gov/newsroom/fact-sheets/calendar-year-2027-hospital-outpatient-prospective-payment-system-opps-ambulatory-surgical-center-0"),
 ("Becker's Hospital Review. Care is leaving the hospital faster than demographics suggest (July 7, 2026).", "https://www.beckershospitalreview.com/strategy/care-is-leaving-the-hospital-faster-than-demographics-suggest-sg2/"),
 ("American Hospital Association. 6 key projections: how healthcare demand will shift over the next 10 years (Aug. 4, 2026).", "https://www.aha.org/aha-center-health-innovation-market-scan/2026-08-04-6-key-projections-how-healthcare-demand-will-shift-over-next-10-years"),
 ("AIA. July 2026 Consensus Construction Forecast (July 20, 2026).", "https://www.aia.org/resource-center/july-2026-consensus-construction-forecast"),
 ("Becker's ASC Review. What CMS' final OPPS 2027 rule means for ASC leaders (Nov. 2026).", "https://www.beckersasc.com/asc-news/what-cms-final-opps-2027-rule-means-for-asc-leaders-more-cases-less-pay/"),
 ("Hall Render. CMS finalizes CY 2027 ASC rule: more covered procedures, lower rates for common services (Nov. 11, 2026).", "https://hallrender.com/2026/11/11/cms-finalizes-cy-2027-asc-rule-more-covered-procedures-lower-rates-for-common-services/"),
 ("CMS / Medicaid.gov. Community engagement implementation guidance.", "https://www.medicaid.gov/resources-for-states/working-families-tax-cut-legislation/community-engagement"),
]
DATA_NOTE = "2026 results: LinkedIn Ads through Windsor.ai, January 1 to December 14, 2026, every campaign or ad set with \"Outlook\" in its name. Conversions are LinkedIn's MQL CAPI conversion. Named leads: HubSpot contacts whose conversion was the LinkedIn lead form for the 2026 outlook. *December is partial."
