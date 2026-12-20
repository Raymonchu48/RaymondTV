from pathlib import Path
from urllib.request import urlopen
import re
import time

countries = dict(es="España", ar="Argentina", us="Estados Unidos", it="Italia", pt="Portugal", br="Brasil", cn="China")
seen = set()
out = ["#EXTM3U"]
for code, country in countries.items():
    for attempt in range(3):
        try:
            with urlopen(f"https://iptv-org.github.io/iptv/countries/{code}.m3u", timeout=40) as response:
                lines = response.read().decode("utf-8-sig").splitlines()
            assert lines[0].startswith("#EXTM3U")
            break
        except Exception:
            if attempt == 2:
                raise
            time.sleep(4)
    start = len(seen)
    info = None
    for line in map(str.strip, lines):
        if line.startswith("#EXTINF:"):
            info = line
        elif line and not line.startswith("#") and info:
            if line.startswith(("https://","http://")) and line not in seen:
                meta = re.sub(r' group-title="[^"]*"', '', info)
                meta = meta.replace("-1", f'-1 group-title="{country}"', 1)
                out.extend([meta,line])
                seen.add(line)
            info = None
    print(country, len(seen)-start)
    if len(seen)==start:
        raise ValueError(country)
Path("RaymondTV.m3u").write_text("\n".join(out)+"\n", encoding="utf-8")
