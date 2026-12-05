import json, os, re, sys, urllib.request

BASE = "https://bdixbd.net"
LIST_URL = os.environ.get("LIST_URL", "")      # set in the workflow
DEVICE = "web-lyih0acj"
STREAM_TEMPLATE = "{base}/play/{id}/web.m3u8?device={device}&token={token}"
SKIP_OFFLINE = True
SKIP_NAMES_STARTING_WITH = ("UDP ",)

def clean_name(n):
    n = n.replace(",", " ")
    n = re.sub(r"(?<!\d)\.|\.(?!\d)", " ", n)
    return " ".join(n.split())

def load():
    if LIST_URL:
        try:
            req = urllib.request.Request(LIST_URL, headers={
                "User-Agent": "Mozilla/5.0",
                "Referer": BASE + "/",
                "Accept": "application/json",
            })
            with urllib.request.urlopen(req, timeout=30) as r:
                data = json.load(r)
            print("Fetched fresh list from site")
            return data
        except Exception as e:
            print("Fetch failed:", e)
    if os.path.exists("list_4.json"):
        print("Using local list_4.json")
        with open("list_4.json", encoding="utf-8") as f:
            return json.load(f)
    sys.exit("No list available - keeping the old playlist.")

data = load()
token = data.get("token", "")
if not token:
    sys.exit("No token in the list - keeping the old playlist.")

lines = ["#EXTM3U"]
count = 0
for c in data.get("channels", []):
    if SKIP_OFFLINE and not c.get("online", True):
        continue
    raw = c.get("name", "Unknown")
    if raw.startswith(SKIP_NAMES_STARTING_WITH):
        continue
    name = clean_name(raw)
    logo = c.get("logo", "")
    if logo and not logo.startswith("http"):
        logo = BASE + logo
    url = STREAM_TEMPLATE.format(base=BASE, id=c["id"], device=DEVICE, token=token)
    lines.append(f'#EXTINF:-1 tvg-id="{c["id"]}" tvg-name="{name}" tvg-logo="{logo}" '
                 f'tvg-chno="{c.get("no", "")}" group-title="{c.get("group", "Other")}",{name}')
    lines.append(url)
    count += 1

if count == 0:
    sys.exit("No channels found - keeping the old playlist.")

with open("playlist_4.m3u", "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
print(f"Wrote {count} channels")
