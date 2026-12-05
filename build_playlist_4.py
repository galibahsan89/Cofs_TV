import json, re

BASE = "https://bdixbd.net"
DEVICE = "web-lyih0acj"   # copied from your sniffed link
STREAM_TEMPLATE = "{base}/play/{id}/web.m3u8?device={device}&token={token}"

SKIP_OFFLINE = True
SKIP_NAMES_STARTING_WITH = ("UDP ",)   # junk entry "UDP 228.2.2.2:1094 #2817"

def clean_name(n):
    n = n.replace(",", " ")
    n = re.sub(r"(?<!\d)\.|\.(?!\d)", " ", n)   # dots become spaces, but "Rs 25.00" stays
    return " ".join(n.split())

with open("list_4.json", "r", encoding="utf-8") as f:
    data = json.load(f)

token = data.get("token", "")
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
    raise SystemExit("No channels found - check the JSON file.")

with open("playlist_4.m3u", "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
print(f"Wrote {count} channels")
