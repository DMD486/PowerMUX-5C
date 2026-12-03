import json, sys, collections
d = json.load(open(sys.argv[1], encoding="utf-8"))
c = collections.Counter(v["type"] for v in d["violations"])
print("violations:", dict(c), "| unconnected:", len(d.get("unconnected_items", [])), "| parity:", len(d.get("schematic_parity", [])))
for v in d["violations"]:
    if v["type"] in sys.argv[2:] or not sys.argv[2:]:
        print(" ", v["type"], v["severity"], "|", v["description"], "|", "; ".join(i["description"] + " @" + str((round(i["pos"]["x"],2), round(i["pos"]["y"],2))) for i in v["items"]))
