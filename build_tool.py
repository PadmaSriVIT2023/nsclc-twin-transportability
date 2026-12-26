"""build_tool.py - Embed the frozen model export into the research tool page.

Reads the numbers it displays directly from derived/ and results/, so it runs
without the manuscript build. Run from anywhere: python3 tool/build_tool.py
"""
import csv, json, pathlib, re

T = pathlib.Path(__file__).resolve().parent
R = T.parent

flow = json.load(open(R / "derived" / "cohort_flow.json"))


def find_tcga(d):
    """Return (n, events) for the analysed TCGA cohort from cohort_flow.json."""
    t = d["TCGA"]
    return int(t["after_complete_case"]), int(t["events"])


def ext_c(cohort):
    with open(R / "results" / "external_validation.csv") as f:
        for row in csv.DictReader(f):
            if row["cohort"] == cohort and row["features"] == "Clinical + mechanistic" and row["learner"] == "CoxPH":
                c, lo, hi = (float(row[k]) for k in ("harrell_c", "harrell_c_lo", "harrell_c_hi"))
                return f"{c:.3f} (95% CI {lo:.3f}–{hi:.3f})"
    raise KeyError(cohort)


n, ev = find_tcga(flow)
model = json.dumps(json.load(open(T / "model_export.json")), separators=(",", ":"))
s = (T / "tool.tmpl.html").read_text()
rep = {"__MODEL__": model, "__N__": str(n), "__EV__": str(ev),
       "__C_ONC__": ext_c("OncoSG"), "__C_NCI__": ext_c("NCI_SherlockLung")}
for k, v in rep.items():
    s = s.replace(k, v)
assert not re.search(r"__(MODEL|N|EV|C_ONC|C_NCI)__", s)
(T / "nsclc_twin_tool.html").write_text(s)
print("tool ok", len(s), "n =", n, "events =", ev)
