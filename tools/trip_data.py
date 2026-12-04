#!/usr/bin/env python3
"""Read or write the trip data block inside index.html.

  python3 tools/trip_data.py dump            > /tmp/d.json   # print the data as pretty JSON
  python3 tools/trip_data.py load /tmp/d.json                # write it back into index.html (validates first)
  python3 tools/trip_data.py check                           # validate what is in index.html
"""
import json, re, sys, pathlib

HTML = pathlib.Path(__file__).resolve().parent.parent / "index.html"
PAT = re.compile(r'(<script type="application/json" id="trip-data">\n)(.*?)(\n</script>)', re.S)
DESTS = {"cr", "ar", "pm", "cn", "tc"}
ORIGINS = {"sfo", "tx", "chi", "dc"}

def read():
    m = PAT.search(HTML.read_text())
    if not m: sys.exit("trip-data block not found in index.html")
    return json.loads(m.group(2).replace("<\\/", "</"))

def validate(d):
    errs = []
    for k in ("checked", "faresChecked", "fares", "options"):
        if k not in d: errs.append("missing top-level key " + k)
    ids = [o.get("id") for o in d.get("options", [])]
    if len(ids) != len(set(ids)): errs.append("duplicate option ids")
    known = set(ids)
    for o in d.get("options", []):
        i = o.get("id")
        for k in ("id", "type", "dest", "name", "hid", "rate", "pros", "cons"):
            if k not in o: errs.append(f"{i}: missing {k}")
        if o.get("dest") not in DESTS: errs.append(f"{i}: bad dest")
        if o.get("type") == "resort":
            for k in ("solo", "dbl", "k4", "k9"):
                if not isinstance(o.get(k), (int, float)): errs.append(f"{i}: {k} must be a number")
        elif o.get("type") == "house":
            if not isinstance(o.get("total"), (int, float)): errs.append(f"{i}: total must be a number")
        else: errs.append(f"{i}: type must be resort or house")
        for k in ("replacedBy", "replaces"):
            if o.get(k) and o[k] not in known: errs.append(f"{i}: {k} points to unknown id {o[k]}")
        if o.get("replacedBy") and not o.get("gone"): errs.append(f"{i}: replacedBy set but not gone")
    for org in ORIGINS:
        for dst in DESTS:
            f = d.get("fares", {}).get(org, {}).get(dst)
            if not f or not isinstance(f.get("p"), (int, float)) or "ap" not in f or "s" not in f:
                errs.append(f"fares.{org}.{dst} missing or incomplete (needs p, ap, s, al)")
    return errs

def block(d):
    opts = ",\n".join(json.dumps(o, ensure_ascii=False) for o in d["options"])
    s = '{"checked":%s,"faresChecked":%s,\n"fares":%s,\n"options":[\n%s\n]}' % (
        json.dumps(d["checked"]), json.dumps(d["faresChecked"]),
        json.dumps(d["fares"], ensure_ascii=False), opts)
    return s.replace("</", "<\\/")

def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    if cmd == "dump":
        print(json.dumps(read(), indent=1, ensure_ascii=False))
    elif cmd == "check":
        e = validate(read()); print("\n".join(e) or "ok"); sys.exit(1 if e else 0)
    elif cmd == "load":
        d = json.loads(pathlib.Path(sys.argv[2]).read_text())
        e = validate(d)
        if e: sys.exit("not saved:\n" + "\n".join(e))
        h = HTML.read_text(); m = PAT.search(h)
        HTML.write_text(h[:m.start(2)] + block(d) + h[m.end(2):])
        print("saved", len(d["options"]), "options")
    else: sys.exit(__doc__)

if __name__ == "__main__": main()
