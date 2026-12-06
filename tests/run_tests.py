#!/usr/bin/env python3
"""OpenPerio test suite.

Runs the real app in headless Chromium and checks the clinical arithmetic,
the classification boundaries, the JSON/CSV round trip, local persistence
and the "delete local data" path.

Setup once:
    pip install playwright
    playwright install chromium

Run:
    python3 tests/run_tests.py
"""

import csv
import os
import pathlib
import sys

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
APP_URL = (ROOT / "index.html").as_uri()

RESULTS = []


def check(name, condition, detail=""):
    RESULTS.append((name, bool(condition), detail))


def reload_clean(page):
    page.evaluate("localStorage.clear()")
    page.reload()
    page.wait_for_timeout(300)


def set_pd(page, tooth, site, value):
    page.fill('.pd[data-t="%s"][data-s="%d"]' % (tooth, site), str(value))


def open_classify(page):
    if page.is_hidden("#classify"):
        page.click("#btn-classify")
        page.wait_for_timeout(150)


def run(page):
    # ---------------------------------------------------------------- structure
    check("32 teeth rendered", page.eval_on_selector_all(".tooth", "els => els.length") == 32)
    check("public API exposed", page.evaluate("typeof window.OpenPerio.version") == "string",
          page.evaluate("window.OpenPerio && window.OpenPerio.version"))

    # ---------------------------------------------------------------- staging
    stage_cases = [
        ((0, 0, 0, False), 0, "no attachment loss"),
        ((1, 0, 0, False), 1, "CAL 1 -> I"),
        ((2, 0, 0, False), 1, "CAL 2 -> I"),
        ((3, 0, 0, False), 2, "CAL 3 -> II"),
        ((4, 0, 0, False), 2, "CAL 4 -> II"),
        ((5, 0, 0, False), 3, "CAL 5 -> III"),
        ((6, 0, 0, False), 3, "CAL 6 -> III"),
        ((4, 15, 0, False), 2, "RBL 15% keeps II"),
        ((2, 15, 0, False), 2, "RBL 15% raises I to II"),
        ((4, 33, 0, False), 3, "RBL 33% raises to III"),
        ((5, 0, 5, False), 4, "5 lost teeth -> IV"),
        ((6, 0, 0, True), 4, "complex rehabilitation on stage III -> IV"),
        ((2, 0, 3, False), 3, "3 lost teeth raise I to III"),
        ((4, 0, 1, False), 3, "1 lost tooth raises II to III"),
        ((2, 0, 0, True), 1, "rehabilitation does not raise a stage I case"),
        ((0, 0, 0, True), 0, "rehabilitation never stages stage 0"),
    ]
    for args, expected, label in stage_cases:
        got = page.evaluate("a => OpenPerio.stageOf(a[0],a[1],a[2],a[3])", list(args))
        check("stage: " + label, got == expected, "expected %s got %s" % (expected, got))

    # ---------------------------------------------------------------- grading
    grade_cases = [
        ((9, 40, "none", "none"), 0, "ratio 0.225 -> A"),
        ((10, 40, "none", "none"), 1, "ratio 0.25 -> B"),
        ((40, 40, "none", "none"), 1, "ratio 1.0 -> B"),
        ((41, 40, "none", "none"), 2, "ratio > 1.0 -> C"),
        ((10, 40, "heavy", "none"), 2, "heavy smoking -> C"),
        ((10, 40, "light", "none"), 1, "light smoking keeps B"),
        ((9, 40, "light", "none"), 1, "light smoking raises A to B"),
        ((9, 40, "none", "ok"), 1, "controlled diabetes raises A to B"),
        ((30, 40, "heavy", "none"), 2, "heavy smoking raises B to C"),
        ((10, 40, "none", "poor"), 2, "HbA1c >= 7 -> C"),
        ((100, 20, "heavy", "poor"), 2, "grade capped at C"),
        ((10, 0, "none", "none"), None, "no age -> no grade"),
        ((10, 17, "none", "none"), None, "under 18 -> no grade"),
        ((10, 18, "none", "none"), 1, "age 18 is graded"),
    ]
    for args, expected, label in grade_cases:
        got = page.evaluate("a => OpenPerio.gradeOf(a[0],a[1],a[2],a[3])", list(args))
        check("grade: " + label, got == expected, "expected %s got %s" % (expected, got))

    # ---------------------------------------------------------------- entry
    set_pd(page, "16", 0, 6)
    set_pd(page, "16", 1, 3)
    page.check("#chk-rec")
    page.fill('.rec[data-t="16"][data-s="0"]', "2")
    page.click('.bop[data-t="16"][data-s="0"]')
    page.wait_for_timeout(200)

    stats = page.evaluate("OpenPerio.compute()")
    check("two sites counted", stats["sites"] == 2, stats["sites"])
    check("max pocket depth 6", stats["maxPd"]["v"] == 6, stats["maxPd"])
    check("max CAL 8 (6+2)", stats["maxCal"]["v"] == 8, stats["maxCal"])
    check("one bleeding site", stats["bop"] == 1, stats["bop"])
    check("BOP 50%", round(stats["bopPct"], 1) == 50.0, stats["bopPct"])
    check("mean PD 4.5", round(stats["meanPd"], 1) == 4.5, stats["meanPd"])
    check("summary shows BOP 50%", "50%" in page.inner_text("#summary"))

    # ---------------------------------------------------------------- CSV
    page.fill("#m-patient", "Smith, John")
    page.fill("#m-date", "2026-11-30")
    page.select_option('.stsel[data-t="18"]', "missing")
    page.select_option('.stsel[data-t="36"]', "implant")
    page.wait_for_timeout(150)
    csv_text = page.evaluate("OpenPerio.csvText()")
    check("CSV starts with a UTF-8 BOM", csv_text.startswith("\ufeff"))
    lines = csv_text.lstrip("\ufeff").splitlines()
    check("CSV header carries date, patient and status",
          lines[0] == "date,patient,file,examiner,tooth,status,site,pd_mm,recession_mm,cal_mm,bop", lines[0])
    check("CSV row for 16 MB with status", ",16,present,MB,6,2,8,1" in csv_text, lines[1:3])
    check("CSV quotes names with a comma", '"Smith, John"' in csv_text)
    teeth_rows = {row[4] for row in csv.reader(lines[1:])}
    check("CSV has a row for every tooth", len(teeth_rows) == 32, len(teeth_rows))
    check("CSV marks a missing tooth", ",18,missing,,,," in csv_text, [l for l in lines if ",18," in l][:1])
    check("CSV marks an implant", ",36,implant," in csv_text, [l for l in lines if ",36," in l][:1])
    check("CSV carries the visit date", lines[1].startswith("2026-11-30,"), lines[1])

    # ---------------------------------------------------------------- JSON round trip
    snapshot = page.evaluate("JSON.stringify(OpenPerio.snapshot())")
    page.evaluate("OpenPerio.clearLocal()")
    check("clearLocal empties the chart", page.evaluate("OpenPerio.compute().sites") == 0)
    page.evaluate("text => OpenPerio.importJSON(text)", snapshot)
    page.wait_for_timeout(200)
    restored = page.evaluate("OpenPerio.compute()")
    check("JSON import restores sites", restored["sites"] == 2, restored["sites"])
    check("JSON import restores CAL", restored["maxCal"]["v"] == 8, restored["maxCal"])
    check("JSON import restores patient", page.input_value("#m-patient") == "Smith, John",
          page.input_value("#m-patient"))
    check("JSON import restores BOP", restored["bop"] == 1)

    # ---------------------------------------------------------------- persistence
    page.reload()
    page.wait_for_timeout(400)
    check("state survives a reload", page.evaluate("OpenPerio.compute().sites") == 2)
    check("patient survives a reload", page.input_value("#m-patient") == "Smith, John")

    # ---------------------------------------------------------------- examples
    expected_examples = {"I": (1, 1), "II": (2, 1), "III": (3, 2), "IV": (4, 2)}
    for key, (stage, grade) in expected_examples.items():
        page.select_option("#m-example", key)
        page.wait_for_timeout(400)
        result = page.evaluate("OpenPerio.classify()")
        check("example %s stage %d" % (key, stage), result["stage"] == stage, result)
        check("example %s grade %d" % (key, grade), result["grade"] == grade, result)

    # ---------------------------------------------------------------- language
    page.click("#btn-lang")
    page.wait_for_timeout(300)
    check("language switch keeps data", page.evaluate("OpenPerio.compute().sites") > 0)
    check("direction switches to LTR", page.get_attribute("html", "dir") == "ltr")

    # ---------------------------------------------------------------- cumulative register
    page.evaluate("OpenPerio.clearLocal()")
    page.evaluate("OpenPerio.clearRegister()")
    set_pd(page, "11", 0, 3)
    page.fill("#m-patient", "Visit One")
    page.fill("#m-date", "2026-11-30")
    page.evaluate("OpenPerio.addVisit()")
    check("register holds the first visit", page.evaluate("OpenPerio.registerCount()") == 1)
    page.fill("#m-patient", "Visit Two")
    page.fill("#m-date", "2026-11-29")
    page.evaluate("OpenPerio.addVisit()")
    check("register holds the second visit", page.evaluate("OpenPerio.registerCount()") == 2)
    check("register badge shows the count", page.inner_text("#register-count") == "2",
          page.inner_text("#register-count"))

    register_csv = page.evaluate("OpenPerio.registerCSV()")
    reg_lines = register_csv.lstrip("\ufeff").splitlines()
    reg_rows = list(csv.reader(reg_lines[1:]))
    check("register CSV is one file with one header", len(reg_lines) == 65, len(reg_lines))
    check("register CSV holds both patients",
          {"Visit One", "Visit Two"} <= {r[1] for r in reg_rows}, {r[0] for r in reg_rows[:2]})
    check("register CSV keeps every tooth per visit",
          len({(r[1], r[4]) for r in reg_rows}) == 64, len(reg_rows))

    page.reload()
    page.wait_for_timeout(400)
    check("register survives a reload", page.evaluate("OpenPerio.registerCount()") == 2)

    # ---------------------------------------------------------------- delete local data
    page.click("#btn-privacy")
    page.click("#btn-delete-local")
    check("delete needs two clicks", page.evaluate("localStorage.getItem('openperio.v1')") is not None)
    page.click("#btn-delete-local")
    page.wait_for_timeout(300)
    check("local storage key removed", page.evaluate("localStorage.getItem('openperio.v1')") is None)
    check("chart emptied after delete", page.evaluate("OpenPerio.compute().sites") == 0)
    check("patient cleared after delete", page.input_value("#m-patient") == "")
    check("register cleared with local data", page.evaluate("OpenPerio.registerCount()") == 0)

    # ---------------------------------------------------------------- boundaries
    check("no stage without measurements", page.evaluate("OpenPerio.classify().missing") == "cal")
    set_pd(page, "46", 2, 4)
    result = page.evaluate("OpenPerio.classify()")
    check("stage without bone loss", result["stage"] == 2 and result["grade"] is None, result)
    check("missing grade reason reported", result["missing"] == "rbl", result)

    # ---------------------------------------------------------------- complexity vs stage IV
    page.evaluate("OpenPerio.clearLocal()")
    set_pd(page, "16", 0, 5)
    page.select_option('.furc[data-t="16"]', "II")
    page.wait_for_timeout(200)
    result = page.evaluate("OpenPerio.classify()")
    check("furcation never raises stage III to IV", result["stage"] == 3, result)
    page.select_option('.furc[data-t="16"]', "0")
    page.select_option('.mob[data-t="16"]', "II")
    page.select_option('.mob[data-t="26"]', "III")
    page.wait_for_timeout(200)
    result = page.evaluate("OpenPerio.classify()")
    check("mobility in two teeth raises stage III to IV", result["stage"] == 4, result)

    # ---------------------------------------------------------------- implants are not staged
    page.evaluate("OpenPerio.clearLocal()")
    set_pd(page, "36", 0, 8)
    page.select_option('.stsel[data-t="36"]', "implant")
    page.wait_for_timeout(200)
    result = page.evaluate("OpenPerio.classify()")
    check("implant-only chart is not staged", result["missing"] == "natural", result)

    # ---------------------------------------------------------------- classification inputs persist
    page.evaluate("OpenPerio.clearLocal()")
    open_classify(page)
    set_pd(page, "14", 0, 4)
    page.fill("#c-age", "45")
    page.fill("#c-rbl", "30")
    page.fill("#c-lost", "2")
    page.select_option("#c-smoke", "heavy")
    page.wait_for_timeout(250)
    before = page.evaluate("OpenPerio.classify()")
    snapshot = page.evaluate("JSON.stringify(OpenPerio.snapshot())")
    check("snapshot carries the classification inputs", '"age":"45"' in snapshot, snapshot[:200])
    page.reload()
    page.wait_for_timeout(400)
    check("age survives reload", page.input_value("#c-age") == "45", page.input_value("#c-age"))
    check("bone loss survives reload", page.input_value("#c-rbl") == "30")
    check("smoking survives reload",
          page.evaluate("document.getElementById('c-smoke').value") == "heavy")
    after = page.evaluate("OpenPerio.classify()")
    check("stage restored after reload", after["stage"] == before["stage"],
          (before["stage"], after["stage"]))
    check("grade restored after reload", after["grade"] == before["grade"],
          (before["grade"], after["grade"]))
    page.evaluate("OpenPerio.clearLocal()")
    page.evaluate("t => OpenPerio.importJSON(t)", snapshot)
    page.wait_for_timeout(250)
    check("JSON import restores age", page.input_value("#c-age") == "45")
    check("JSON import restores stage",
          page.evaluate("OpenPerio.classify()")["stage"] == before["stage"])

    # ---------------------------------------------------------------- CSV recession is honest
    page.evaluate("OpenPerio.clearLocal()")
    set_pd(page, "21", 0, 5)
    set_pd(page, "21", 1, 4)
    page.check("#chk-rec")
    page.fill('.rec[data-t="21"][data-s="0"]', "1")
    page.wait_for_timeout(250)
    csv_text = page.evaluate("OpenPerio.csvText()")
    rows = {r[6]: r for r in csv.reader(csv_text.lstrip("\ufeff").splitlines()[1:]) if r[4] == "21"}
    check("recorded recession is exported", rows["MB"][8] == "1" and rows["MB"][9] == "6", rows["MB"])
    check("unrecorded recession stays empty", rows["B"][8] == "", rows["B"])

    # ---------------------------------------------------------------- missing tooth drops its data
    page.evaluate("OpenPerio.clearLocal()")
    set_pd(page, "22", 0, 6)
    set_pd(page, "22", 1, 5)
    page.check("#chk-rec")
    page.fill('.rec[data-t="22"][data-s="0"]', "1")
    before_sites = page.evaluate("OpenPerio.compute().sites")
    check("two sites counted before the tooth is marked missing", before_sites == 2, before_sites)
    page.select_option('.stsel[data-t="22"]', "missing")
    page.wait_for_timeout(250)
    cleared = page.evaluate("JSON.parse(localStorage.getItem('openperio.v1')).teeth['22'].sites")
    check("missing tooth clears its sites",
          all(s["pd"] == "" and s["rec"] == "" and not s["bop"] for s in cleared), cleared)
    check("missing tooth clears mobility and furcation",
          page.evaluate("OpenPerio.snapshot().teeth['22'].mob") == "0" and
          page.evaluate("OpenPerio.snapshot().teeth['22'].furc") == "0")
    check("cleared tooth leaves the summary", page.evaluate("OpenPerio.compute().sites") == 0)
    csv_text = page.evaluate("OpenPerio.csvText()")
    rows22 = [r for r in csv.reader(csv_text.lstrip("\ufeff").splitlines()[1:]) if r[4] == "22"]
    check("missing tooth exports one empty row", len(rows22) == 1 and rows22[0][7] == "", rows22)

    # ---------------------------------------------------------------- 5 mm is counted
    page.evaluate("OpenPerio.clearLocal()")
    if page.evaluate("document.documentElement.lang") == "en":
        page.click("#btn-lang")
        page.wait_for_timeout(300)
    set_pd(page, "16", 0, 5)
    page.wait_for_timeout(250)
    stats = page.evaluate("OpenPerio.compute()")
    check("5 mm counts as >=4", stats["ge4"] == 1, stats)
    check("5 mm counts as >=5", stats["ge5"] == 1, stats)
    check("5 mm is not >=6", stats["ge6"] == 0, stats)
    check("5 mm gets its own colour band",
          page.eval_on_selector('.pd[data-t="16"][data-s="0"]', "e => e.className") == "pd five")
    check("4 mm keeps the amber band",
          page.eval_on_selector('.pd[data-t="16"][data-s="1"]', "e => e.className") == "pd")
    page.fill('.pd[data-t="16"][data-s="1"]', "4")
    page.wait_for_timeout(200)
    check("4 mm is amber",
          page.eval_on_selector('.pd[data-t="16"][data-s="1"]', "e => e.className") == "pd deep")
    summary_text = page.inner_text("#summary")
    check("summary shows a >=5 chip", "5 مم فأكثر" in summary_text, summary_text)

    # ---------------------------------------------------------------- Arabic labels read correctly
    legend = page.inner_text("#arch-upper .legend")
    check("legend no longer shows a mirrored >= sign", "≥" not in legend, legend)
    check("legend names all three bands",
          "4 مم" in legend and "5 مم" in legend and "6 مم فأكثر" in legend, legend)
    check("patient field keeps its full label",
          "اسم المريض / الرمز" in page.inner_text(".meta"), page.inner_text(".meta"))

    # ---------------------------------------------------------------- printing carries the classification
    page.evaluate("OpenPerio.clearLocal()")
    set_pd(page, "16", 0, 6)
    if not page.is_hidden("#classify"):
        page.click("#btn-classify")
    page.wait_for_timeout(200)
    check("classification starts collapsed", page.is_hidden("#classify"))
    page.evaluate("window.dispatchEvent(new Event('beforeprint'))")
    page.wait_for_timeout(200)
    check("print opens the classification for a measured case", page.is_visible("#classify"))
    page.evaluate("window.dispatchEvent(new Event('afterprint'))")
    page.wait_for_timeout(200)
    check("screen returns to collapsed after print", page.is_hidden("#classify"))

    # ---------------------------------------------------------------- missing tooth locks its controls
    page.evaluate("OpenPerio.clearLocal()")
    set_pd(page, "24", 0, 5)
    page.select_option('.stsel[data-t="24"]', "missing")
    page.wait_for_timeout(250)
    check("missing tooth disables bleeding",
          page.get_attribute('.bop[data-t="24"][data-s="0"]', "disabled") is not None)
    check("missing tooth disables mobility",
          page.get_attribute('.mob[data-t="24"]', "disabled") is not None)
    check("missing tooth disables furcation",
          page.get_attribute('.furc[data-t="24"]', "disabled") is not None)
    page.select_option('.stsel[data-t="24"]', "present")
    page.wait_for_timeout(200)
    check("reverting to present re-enables the sites",
          page.get_attribute('.pd[data-t="24"][data-s="0"]', "disabled") is None)

    # ---------------------------------------------------------------- under 18
    page.evaluate("OpenPerio.clearLocal()")
    open_classify(page)
    set_pd(page, "11", 0, 4)
    page.fill("#c-age", "15")
    page.fill("#c-rbl", "20")
    page.wait_for_timeout(200)
    result = page.evaluate("OpenPerio.classify()")
    check("no grade under 18", result["grade"] is None and result["missing"] == "age", result)


def launch_browser(p):
    """Use the bundled Chromium; fall back to a system Chrome when it is missing."""
    try:
        return p.chromium.launch()
    except Exception:
        channel = os.environ.get("OPENPERIO_BROWSER_CHANNEL", "chrome")
        try:
            return p.chromium.launch(channel=channel)
        except Exception:
            path = os.environ.get("CHROME_PATH")
            if not path:
                raise
            return p.chromium.launch(executable_path=path)


def main():
    with sync_playwright() as p:
        browser = launch_browser(p)
        page = browser.new_page(viewport={"width": 1440, "height": 1000})
        console_errors = []
        page.on("pageerror", lambda e: console_errors.append(str(e)))
        page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
        page.on("dialog", lambda d: d.dismiss())

        requests = []
        page.on("request", lambda r: requests.append(r.url))

        page.goto(APP_URL)
        page.wait_for_timeout(400)
        reload_clean(page)

        run(page)

        check("no JavaScript errors", not console_errors, console_errors[:3])
        external = [u for u in requests if not u.startswith("file:")]
        check("no network requests", not external, external[:3])

        browser.close()

    failed = [r for r in RESULTS if not r[1]]
    for name, ok, detail in RESULTS:
        print(("PASS  " if ok else "FAIL  ") + name + ("" if ok else "  ->  " + str(detail)))
    print("\n%d passed, %d failed, %d total" % (len(RESULTS) - len(failed), len(failed), len(RESULTS)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
