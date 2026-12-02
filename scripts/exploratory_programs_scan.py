"""Scan big-company job boards for open exploratory / early-year student programs.

Collects from public endpoints only (Greenhouse, Lever, Ashby, Workday CXS,
Microsoft, Amazon, Google) plus community lists used purely for discovery.
Writes raw candidates as JSON; a human/agent still confirms each one at the employer.

Usage: python -I exploratory_programs_scan.py <out.json>

If antivirus software intercepts TLS on your machine, point REQUESTS_CA_BUNDLE at a file
holding certifi's CAs plus your antivirus root cert. A run takes about 15 minutes.
"""
import concurrent.futures as cf
import html
import json
import re
import sys
import urllib.parse
from datetime import date

import requests

HEADERS = {"User-Agent": "Mozilla/5.0 (career-ops exploratory scan)", "Accept": "application/json"}
TIMEOUT = 30

# Title alone is enough: these words name an early-year program.
STRONG_TITLE = re.compile(
    r"explor(e|atory)\b|sophomore|freshm[ae]n|first[- ]year|second[- ]year|1st[- ]year|2nd[- ]year"
    r"|underclass|early[- ]insight|insights? (day|week|program|programme|series|event|forum|session)"
    r"|discover(y)?\b.*(day|program|event|week|series|session)|discover (citadel|day)"
    r"|externship|\bextern\b|pre[- ]?intern|sneak peek|launchpad|first play|\bignite\b|futureforce"
    r"|early (id|identification|engineering|engagement|talent program|career program)"
    r"|spring week|winter week|immersion|emerging talent|step intern|\bpropel\b"
    r"|possibilities|freshman|rising (sophomore|junior)|\bbridge\b.*(program|student)",
    re.I,
)
# Title words that only count when the posting also mentions early-year students.
WEAK_TITLE = re.compile(r"fellow|academy|bootcamp|boot camp|intensive|pathway|program|insight|early career|intern", re.I)
EARLY_TEXT = re.compile(
    r"[^.\n]{0,140}(first[- ]year (student|undergrad|college|university)|freshm[ae]n|sophomores?\b"
    r"|second[- ]year (student|undergrad|college|university)|rising (sophomore|junior)|class of (2029|2030)"
    r"|graduat\w*[^.\n]{0,50}\b(2029|2030)\b|\b(2029|2030)\b[^.\n]{0,30}graduat)[^.\n]{0,140}",
    re.I,
)
SENIOR = re.compile(r"\b(senior|staff|principal|manager|director|lead|head of|vp|phd)\b", re.I)

GREENHOUSE = """affirm airbnb akunacapital anthropic appian asana block bloomberg brex chime citadel cloudflare
coinbase databricks datadog discord doordashusa dropbox duolingo elastic epicgames faire figma fiveringsllc flexport
gitlab gleanwork gusto hudsonrivertrading instacart janestreet jumptrading khanacademy lyft mercury mongodb nextdoor
okta point72 pinterest reddit riotgames robinhood roblox samsara scaleai spacex stripe towerresearchcapital twilio
twitch twosigma vercel verkada virtu waymo zscaler sofi peloton squarespace yext etsy wayfair hubspot snap
drw oldmissioncapital optiver imc jumpcloud lucidmotors rivian nuro intuitive toast rubrik""".split()
GREENHOUSE_EU = ["imc", "optiver", "flowtraders", "qube"]
LEVER = "palantir spotify zoox wealthfront plaid netflix attentive".split()
ASHBY = "openai notion ramp snowflake plaid perplexity replit cursor benchling whatnot".split()
WORKDAY = [
    ("salesforce", "wd12", "External_Career_Site"), ("nvidia", "wd5", "NVIDIAExternalCareerSite"),
    ("visa", "wd5", "Visa_Early_Careers"), ("lowes", "wd5", "LWS_External_CS"), ("capitalone", "wd12", "Capital_One"),
    ("adobe", "wd5", "external_experienced"), ("intel", "wd1", "External"), ("cisco", "wd5", "Cisco_Careers"),
    ("workday", "wd5", "Workday"), ("dell", "wd1", "External"), ("paypal", "wd1", "jobs"),
    ("walmart", "wd5", "WalmartExternal"), ("target", "wd5", "targetcareers"), ("mastercard", "wd1", "CorporateCareers"),
    ("blackrock", "wd1", "BlackRock_Professional"), ("ms", "wd5", "External"), ("boeing", "wd1", "EXTERNAL_CAREERS"),
    ("ngc", "wd1", "Northrop_Grumman_External_Site"), ("verizon", "wd12", "verizon-careers"),
    ("comcast", "wd5", "Comcast_Careers"), ("disney", "wd5", "disneycareer"), ("warnerbros", "wd5", "global"),
    ("nike", "wd1", "nke"), ("hp", "wd5", "ExternalCareerSite"), ("hpe", "wd5", "WFMathpe"), ("autodesk", "wd1", "Ext"),
    ("crowdstrike", "wd5", "crowdstrikecareers"), ("zillow", "wd5", "Zillow_Group_External"), ("3m", "wd1", "Search"),
    ("pfizer", "wd1", "PfizerCareers"), ("fmr", "wd1", "FidelityCareers"), ("wf", "wd1", "WellsFargoJobs"),
    ("citi", "wd5", "2"), ("statestreet", "wd1", "Global"), ("bnymellon", "wd1", "BNY"), ("qualcomm", "wd5", "External"),
    ("amd", "wd1", "External"), ("micron", "wd1", "External"), ("broadcom", "wd1", "External_Career"),
    ("analogdevices", "wd1", "External"), ("accenture", "wd103", "AccentureCareers"), ("pwc", "wd3", "Global_Experienced_Careers"),
    ("snapchat", "wd1", "snap"), ("yahoo", "wd5", "careers"), ("pg", "wd5", "1000"), ("intuit", "wd1", "Intuit"),
    ("tmobile", "wd1", "External"), ("lmco", "wd1", "LMCareers"), ("rtx", "wd5", "RTX"), ("gm", "wd5", "Careers_GM"),
    ("ford", "wd1", "Careers"), ("att", "wd1", "ATTGeneral"), ("usbank", "wd1", "US_Bank_Careers"),
    ("schwab", "wd5", "SchwabCareers"), ("cvshealth", "wd1", "CVS_Health_Careers"), ("homedepot", "wd5", "CareerDepot"),
    ("kohls", "wd1", "kohlscareers"), ("cat", "wd5", "CaterpillarCareers"), ("deere", "wd5", "External"),
]
WORKDAY_TERMS = ["sophomore", "freshman", "first year", "second year", "exploratory", "explore", "early insight",
                 "insight program", "discovery program", "externship", "early career program", "underclassmen"]
MICROSOFT_TERMS = ["explore", "first-year", "sophomore", "second-year", "freshman"]
AMAZON_TERMS = ["propel", "sophomore", "first year", "freshman", "exploratory", "future engineer"]
GOOGLE_TERMS = ["sophomore", "first year student", "STEP intern", "freshman", "explore"]
COMMUNITY_LISTS = [
    "https://raw.githubusercontent.com/SimplifyJobs/Summer2027-Internships/dev/.github/scripts/listings.json",
    "https://raw.githubusercontent.com/vanshb03/Summer2027-Internships/dev/.github/scripts/listings.json",
]


def strip_html(text):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html.unescape(html.unescape(text or "")))).strip()


def classify(company, title, url, source, location="", text="", posted=""):
    """Return a candidate record, or None when the posting is not an early-year program."""
    plain = strip_html(text)
    strong = bool(STRONG_TITLE.search(title))
    quote = EARLY_TEXT.search(plain)
    if not strong and not (quote and WEAK_TITLE.search(title)):
        return None
    if SENIOR.search(title) and not strong:
        return None
    return {
        "company": company, "title": title, "url": url, "source": source, "location": location, "posted": posted,
        "match": "title" if strong else "text",
        "quote": quote.group(0).strip() if quote else "",
    }


def greenhouse(slug, host="boards-api.greenhouse.io"):
    data = requests.get(f"https://{host}/v1/boards/{slug}/jobs?content=true", headers=HEADERS, timeout=TIMEOUT).json()
    rows = []
    for j in data.get("jobs", []):
        rows.append(classify(j.get("company_name") or slug, j["title"], j["absolute_url"], "greenhouse",
                             (j.get("location") or {}).get("name", ""), j.get("content", ""), (j.get("first_published") or j.get("updated_at") or "")[:10]))
    return rows


def lever(slug):
    data = requests.get(f"https://api.lever.co/v0/postings/{slug}?mode=json", headers=HEADERS, timeout=TIMEOUT).json()
    if not isinstance(data, list):
        return []
    return [classify(slug, j["text"], j["hostedUrl"], "lever", (j.get("categories") or {}).get("location", ""),
                     j.get("descriptionPlain", "") + " " + " ".join(strip_html(x.get("content", "")) for x in j.get("lists", [])) + " " + j.get("additionalPlain", ""))
            for j in data]


def ashby(slug):
    data = requests.get(f"https://api.ashbyhq.com/posting-api/job-board/{slug}", headers=HEADERS, timeout=TIMEOUT).json()
    return [classify(slug, j["title"], j["jobUrl"], "ashby", j.get("location", ""), j.get("descriptionPlain", ""), (j.get("publishedAt") or "")[:10])
            for j in data.get("jobs", [])]


def workday(tenant, wd, site):
    base = f"https://{tenant}.{wd}.myworkdayjobs.com"
    seen, rows = set(), []
    for term in WORKDAY_TERMS:
        resp = requests.post(f"{base}/wday/cxs/{tenant}/{site}/jobs", headers={**HEADERS, "Content-Type": "application/json"},
                             json={"appliedFacets": {}, "limit": 20, "offset": 0, "searchText": term}, timeout=TIMEOUT)
        if resp.status_code != 200:
            raise RuntimeError(f"HTTP {resp.status_code}")
        for j in resp.json().get("jobPostings", []):
            path = j.get("externalPath", "")
            if path in seen:
                continue
            seen.add(path)
            url = f"{base}/{site}{path}"
            rows.append(classify(tenant, j.get("title", ""), url, "workday", j.get("locationsText", ""), "", j.get("postedOn", "")))
    return rows


def microsoft():
    rows = []
    for term in MICROSOFT_TERMS:
        url = "https://apply.careers.microsoft.com/api/pcsx/search?" + urllib.parse.urlencode({"domain": "microsoft.com", "query": term, "start": 0, "sort_by": "timestamp"})
        data = requests.get(url, headers=HEADERS, timeout=TIMEOUT).json()
        for j in (data.get("data") or {}).get("positions", []):
            rows.append(classify("Microsoft", j.get("name", ""), "https://apply.careers.microsoft.com" + (j.get("positionUrl") or ""),
                                 "microsoft", "; ".join(j.get("locations") or []), ""))
    return rows


def amazon():
    rows = []
    for term in AMAZON_TERMS:
        url = "https://www.amazon.jobs/en/search.json?" + urllib.parse.urlencode({"base_query": term, "result_limit": 50, "sort": "recent"})
        data = requests.get(url, headers=HEADERS, timeout=TIMEOUT).json()
        for j in data.get("jobs", []):
            rows.append(classify("Amazon", j.get("title", ""), "https://www.amazon.jobs" + j.get("job_path", ""), "amazon",
                                 j.get("normalized_location", ""), j.get("description", "") + " " + j.get("basic_qualifications", ""), j.get("posted_date", "")))
    return rows


def google():
    rows = []
    for term in GOOGLE_TERMS:
        url = "https://www.google.com/about/careers/applications/jobs/results/?" + urllib.parse.urlencode({"q": term, "employment_type": "INTERN", "sort_by": "date"})
        page = requests.get(url, headers={**HEADERS, "Accept": "text/html"}, timeout=TIMEOUT).text
        for m in re.finditer(r'<h3 class="[^"]*">([^<]+)</h3>', page):
            rows.append(classify("Google", html.unescape(m.group(1)), url, "google"))
    return rows


def community(url):
    data = requests.get(url, headers=HEADERS, timeout=60).json()
    rows = []
    for j in data:
        if not (j.get("active") and j.get("is_visible", True)):
            continue
        rows.append(classify(j.get("company_name", ""), j.get("title", ""), j.get("url", ""), "community:" + url.split("/")[3],
                             "; ".join(j.get("locations") or [])))
    return rows


def main(out_path):
    jobs = {}
    with cf.ThreadPoolExecutor(max_workers=16) as pool:
        for s in GREENHOUSE:
            jobs[pool.submit(greenhouse, s)] = f"greenhouse:{s}"
        for s in GREENHOUSE_EU:
            jobs[pool.submit(greenhouse, s, "boards-api.eu.greenhouse.io")] = f"greenhouse-eu:{s}"
        for s in LEVER:
            jobs[pool.submit(lever, s)] = f"lever:{s}"
        for s in ASHBY:
            jobs[pool.submit(ashby, s)] = f"ashby:{s}"
        for t in WORKDAY:
            jobs[pool.submit(workday, *t)] = f"workday:{t[0]}"
        for fn in (microsoft, amazon, google):
            jobs[pool.submit(fn)] = fn.__name__
        for u in COMMUNITY_LISTS:
            jobs[pool.submit(community, u)] = "community:" + u.split("/")[3]

        rows, status = [], {}
        for fut in cf.as_completed(jobs):
            name = jobs[fut]
            try:
                found = [r for r in fut.result() if r]
                rows.extend(found)
                status[name] = len(found)
            except Exception as exc:
                status[name] = f"ERROR {type(exc).__name__}: {str(exc)[:80]}"

    seen, unique = set(), []
    for r in rows:
        key = r["url"].split("?")[0].rstrip("/").lower() + "|" + r["title"].lower()
        if key not in seen:
            seen.add(key)
            unique.append(r)
    unique.sort(key=lambda r: (r["match"] != "title", r["company"].lower(), r["title"].lower()))
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump({"scanned": date.today().isoformat(), "status": status, "candidates": unique}, f, ensure_ascii=False, indent=1)
    errors = {k: v for k, v in status.items() if isinstance(v, str)}
    print(f"sources={len(status)} errors={len(errors)} candidates={len(unique)}")
    for k, v in sorted(errors.items()):
        print(" ", k, v)


if __name__ == "__main__":
    main(sys.argv[1])
