"""Exercise the delivered standalone viewer and capture its real rendered frames."""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

from package_exterior import ATLAS, DIST, GENERATED, PACKAGE, sha256

READY = "window.__CAMPUS__?.status?.ready || window.__CAMPUS__?.error"
STATUS = "window.__CAMPUS__.status"
QA = DIST / "qa" / "exterior"


def launch(pw, channel=None):
    args = ["--enable-webgl", "--ignore-gpu-blocklist", "--disable-dev-shm-usage"]
    if not channel:
        args.extend(["--enable-unsafe-swiftshader", "--use-angle=swiftshader"])
    return pw.chromium.launch(channel=channel, args=args, headless=True)


def open_page(browser, width, height, phone=False, locale="en-US", block_storage=False):
    page = browser.new_page(
        viewport={"width": width, "height": height},
        locale=locale,
        reduced_motion="reduce",
        device_scale_factor=1,
        is_mobile=phone,
        has_touch=phone,
        offline=True,
        accept_downloads=True,
    )
    errors = []
    page.set_default_timeout(90000)
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: errors.append(m.text[:800]) if m.type == "error" else None)
    page.on("request", lambda r: errors.append(r.url[:120]) if r.url.startswith(("http:", "https:")) else None)
    if block_storage:
        page.add_init_script("""Object.defineProperty(window, 'localStorage', {
          get(){throw new DOMException('Storage disabled','SecurityError')}
        })""")
    page.goto((PACKAGE / "index.html").as_uri(), wait_until="domcontentloaded")
    wait_ready(page)
    return page, errors


def wait_ready(page):
    page.wait_for_function(READY, timeout=180000)
    failure = page.evaluate("window.__CAMPUS__.error")
    if failure:
        raise RuntimeError(failure)
    info = page.evaluate(STATUS)
    assert info["sites"] >= 53 and info["triangles"] > 50000, info
    assert info["shadows"] and info["mirror"] and not info["walk"], info
    assert page.locator("#splash").is_hidden()
    return info


def choose(page, key):
    frames = page.evaluate(STATUS)["frames"]
    page.click("#choose")
    page.click(f'[data-camera="{key}"]')
    page.wait_for_function(
        """([key,prev])=>{const s=window.__CAMPUS__.status
        return s.station===key && s.frames>prev && !s.flying}""", arg=[key, frames])


def captures(browser, thumbnails=False):
    width, height = (428, 236) if thumbnails else (1680, 996)
    path = ATLAS / "views" if thumbnails else QA / "renders"
    path.mkdir(parents=True, exist_ok=True)
    page, errors = open_page(browser, width, height)
    if page.evaluate(STATUS)["quality"] != "high":
        page.click("#options")
        page.click('[data-quality="high"]')
        page.click("#options")
    page.add_style_tag(content="#hud,#markers{opacity:0!important}")
    scene = json.loads((GENERATED / "campus.json").read_bytes())
    start = time.monotonic()
    for key in scene["cameras"]:
        choose(page, key)
        assert not errors, errors
        page.screenshot(path=path / f"{key}.jpg", type="jpeg", quality=86 if thumbnails else 94)
    print(f"Captured {len(scene['cameras'])} views in {time.monotonic()-start:.1f} s at {width} × {height}")
    page.context.close()


def query(page, term, site):
    page.click("#query")
    page.fill("#query", term)
    page.press("#query", "Enter")
    page.wait_for_function("site=>window.__CAMPUS__.status.site===site", arg=site)
    page.wait_for_selector("#details")
    assert page.locator("#details a").count() >= 1


def pin_glass(page):
    page.click("#notes")
    page.click('[data-action="add"]')
    width, height = page.viewport_size.values()
    if width > height:
        x, y = round(width * .29), round(height * .34)
    else:
        x, y = round(width * .30), round(height * .39)
    if width < height:
        page.touchscreen.tap(x, y)
    else:
        page.mouse.click(x, y)
    page.wait_for_selector("#visitForm", timeout=12000)
    assert "LRC" in page.locator("#overlay").inner_text()
    return x, y


def fill_visit(page):
    page.fill("#observer", "QA")
    page.fill("#start", "2026-10-01T13:05")
    page.fill("#end", "2026-10-01T13:15")
    page.fill("#effort", "11")
    submit = '#visitForm button[type="submit"]'
    page.click(submit)
    assert page.locator("#visitError").inner_text()
    page.fill("#effort", "10")
    page.click(submit)
    assert page.locator("#visitError").inner_text()
    page.fill("#count", "0")
    page.fill("#notesText", "窗下巡查 <em>sample</em>")
    page.click(submit)
    page.wait_for_selector(".visit-card")
    assert page.locator(".visit-card em").count() == 0
    assert page.evaluate(STATUS)["visits"] == 1


def export_notes(page):
    with page.expect_download() as event:
        page.click('[data-action="save-file"]')
    return json.loads(event.value.path().read_bytes())


def restore(page, backup, confirm=True):
    page.set_input_files("#importFile", {"name": "example.json", "mimeType": "application/json",
                                        "buffer": json.dumps(backup).encode()})
    if confirm:
        page.click('[data-action="confirm-import"]')
    else:
        page.wait_for_function("!!document.querySelector('#importError')?.textContent")


def test_records(page):
    pin_glass(page)
    fill_visit(page)
    saved = export_notes(page)
    record = saved["visits"][0]
    assert record["site"] == "LRC" and record["state"] == "completed" and record["count"] == 0
    assert record["start"] == "2026-10-01T13:05:00+08:00"
    assert record["finish"] == "glass", record["finish"]
    assert record["asset"] == sha256(GENERATED / "BNBU_Exterior.glb")
    page.click('[data-action="edit"]')
    page.fill("#notesText", "Window at the foot of the steps")
    page.click('#visitForm button[type="submit"]')
    page.click('[data-action="repeat"]')
    page.fill("#start", "2026-10-02T13:05")
    page.fill("#end", "2026-10-02T13:15")
    page.select_option("#state", "interrupted")
    assert page.locator("#findings").is_hidden()
    page.click('#visitForm button[type="submit"]')
    second = export_notes(page)
    assert len(second["visits"]) == 2
    assert second["visits"][0]["count"] is None and second["visits"][0]["effortMinutes"] is None
    assert second["visits"][1]["point"] == second["visits"][0]["point"]
    restore(page, second)
    assert page.evaluate(STATUS)["visits"] == 2
    restore(page, saved, confirm=False)
    assert "ID" in page.inner_text("#importError")
    restore(page, {"format": "other"}, confirm=False)
    assert export_notes(page) == second
    page.once("dialog", lambda dialog: dialog.accept())
    page.locator('[data-action="delete"]').first.click()
    assert page.evaluate(STATUS)["visits"] == 1
    page.reload(wait_until="domcontentloaded")
    assert wait_ready(page)["visits"] == 1
    choose(page, "gate")
    page.click("#notes")
    page.click('[data-action="revisit"]')
    assert page.evaluate(STATUS)["view"] == record["view"]
    page.wait_for_selector(".marker.active")
    page.click("#notes")
    restore(page, second)
    assert page.evaluate(STATUS)["visits"] == 2
    page.click("#notes")
    return record["finish"]


def compare(page, phone=False):
    original=page.evaluate(STATUS)
    (page.tap if phone else page.click)("#compare")
    assert page.locator("#reference option").count()==5
    assert page.evaluate(STATUS)["comparison"]=="waterfront"
    def loaded():
        page.wait_for_function("()=>{const el=document.querySelector('#matchPhoto');return el.complete && el.naturalWidth>0}")
    loaded()
    wipe=page.locator("#wipe")
    value=lambda:int(wipe.get_attribute("aria-valuenow"))
    assert value()==50
    if phone:
        box=page.locator("#matchView").bounding_box()
        cdp=page.context.new_cdp_session(page)
        for kind,x in [("touchStart",.5),("touchMove",.75),("touchEnd",None)]:
            points=[{"x":box["x"]+box["width"]*x,"y":box["y"]+.5*box["height"]}] if x else []
            cdp.send("Input.dispatchTouchEvent",{"type":kind,"touchPoints":points})
        cdp.detach()
        assert 73<=value()<=77,value()
        # Let Chromium finish recognizing the synthetic drag before the next tap.
        page.wait_for_timeout(480)
        page.screenshot(path=QA/"phone-compare.png")
        page.tap("#exitCompare",timeout=6000)
        page.wait_for_selector("#compareSheet",state="hidden",timeout=6000)
    else:
        for key,frac in [("ArrowRight",53),("End",100),("Home",0)]:
            wipe.press(key)
            assert value()==frac
        for key in ("island","gate","gallery","waterfront","dusk"):
            page.select_option("#reference",key)
            loaded()
            assert value()==50 and page.evaluate(STATUS)["comparison"]==key
            assert page.locator("#matchCredit a").count()==2
            assert "creativecommons.org" in page.locator("#matchCredit a").nth(1).get_attribute("href")
            page.screenshot(path=QA/f"compare-{key}.png")
        assert page.evaluate(STATUS)["mood"]==2
        view=page.evaluate(STATUS)["view"]
        page.press("#matchFov","ArrowRight")
        assert view[-1]!=page.evaluate(STATUS)["view"][-1]
        page.click("#resetMatch")
        assert view==page.evaluate(STATUS)["view"]
        with page.expect_download() as event:
            page.click("#snapshot")
        png=event.value.path().read_bytes()
        assert png.startswith(b"\x89PNG") and len(png)>10000
        page.set_input_files("#photoFile",{"name":"notes.txt","mimeType":"text/plain","buffer":b"not a photo"})
        page.wait_for_selector("#matchError")
        assert "35 MB" in page.inner_text("#matchError")
        page.set_input_files("#photoFile",{"name":"test.png","mimeType":"image/png","buffer":png})
        page.wait_for_function("window.__CAMPUS__.status.comparison==='local'")
        loaded()
        assert page.locator("#matchCredit a").count()==0
        assert page.locator("#matchError").is_hidden()
        assert page.evaluate(STATUS)["view"]==original["view"]
        page.keyboard.press("Escape")
    page.wait_for_selector("#compareSheet",state="hidden")
    assert page.get_attribute("#matchPhoto","src") is None
    after=page.evaluate(STATUS)
    for key in ("station","walk","mood","view","comparison"):
        assert original[key]==after[key],(original,after)


def inspection(page, phone=False):
    """A zoom should leave the eye fixed and increase visible detail."""
    page.click('#choose')
    page.click('[data-tab="online"]')
    photos=page.locator('#stations .tour-list a')
    assert photos.count()==10
    assert all('4dmodel.com/UICcode/code/' in url for url in photos.evaluate_all('(links)=>links.map(a=>a.href)'))
    page.click('[data-tab="local"]')
    page.click('[data-camera="residences"]')
    page.wait_for_function("window.__CAMPUS__.status.station==='residences'")
    before=page.evaluate(STATUS)
    page.click("#lens")
    assert page.evaluate(STATUS)["lens"]
    if phone:
        cdp=page.context.new_cdp_session(page)
        def pinch(kind,d):
            cdp.send("Input.dispatchTouchEvent", {"type":kind,
                "touchPoints":[] if kind=="touchEnd" else
                [{"x":176+sign*d,"y":409,"id":j} for j,sign in enumerate((-1,1))]})
        pinch("touchStart",31)
        for d in [41,69,82,103,128]:
            pinch("touchMove",d)
        pinch("touchEnd",0)
        cdp.detach()
    else:
        page.mouse.move(542,418)
        page.mouse.wheel(0,-270)
        page.mouse.wheel(0,-270)
    page.wait_for_function('v=>window.__CAMPUS__.status.view[6]<v[6]*.66',arg=before["view"])
    page.wait_for_function('d=>window.__CAMPUS__.status.detailScale>d*1.35',arg=before["detailScale"])
    zoomed=page.evaluate(STATUS)
    assert zoomed["view"][:3]==before["view"][:3] and zoomed["view"][3:6]!=before["view"][3:6]
    page.screenshot(path=QA / ("phone-inspection.png" if phone else "inspection.png"))
    if not phone:
        page.mouse.move(530,442)
        page.mouse.down()
        page.mouse.move(630,453,steps=4)
        page.mouse.up()
        turned=page.evaluate(STATUS)
        assert turned["view"][:3]==before["view"][:3] and turned["view"][3:6]!=zoomed["view"][3:6]
        page.keyboard.press("Escape")
    else:
        page.tap("#lens")
    assert not page.evaluate(STATUS)["lens"]
    assert abs(page.evaluate(STATUS)["view"][6]-before["view"][6])<.005
    page.click("#brand")


def study(page, phone=False):
    """Use the real offline model, including file round trips and an invalid import."""
    before = page.evaluate(STATUS)
    assert before["study"] is None and page.locator("#labSheet").is_hidden()
    click = page.tap if phone else page.click

    def state():
        return page.evaluate(STATUS)["study"]

    click("#labOpen")
    start = state()
    assert start["zone"] == "artsSide" and start["first"] == "selected"
    assert start["count"] == 3077 and sum(start["counts"].values()) == 280
    assert not start["settings"]["dots"] and not start["isolated"]
    assert start["approach"] == [0, .5, .9]
    page.screenshot(path=QA / ("lab-phone.png" if phone else "lab-v16.png"))
    click("#labNext")
    assert state()["id"] != start["id"]
    click("#labPrev")
    assert state()["id"] == start["id"]
    if not phone:
        click("#labAlign")
        aligned = state()
        assert aligned["glint"] and aligned["mode"] == "eye"
        assert aligned["settings"]["minute"] in aligned["glintTimes"]
        click("#labNextTime")
        at_time = state()
        assert at_time["glint"] and at_time["settings"]["minute"] in aligned["glintTimes"]
        for key in ("angle", "pitch", "distance", "steer"):
            assert aligned["settings"][key] == at_time["settings"][key]
        click("#labReset")
        assert state()["settings"] == start["settings"]
    click("#labSpots button:nth-child(2)")
    assert state()["spot"] == 1 and state()["mode"] == "eye"
    assert not state()["plantDetail"]
    click("#labPlantDetail")
    layers = state()
    assert layers["plantDetail"] and page.locator("#labLayers").is_visible()
    assert page.locator("#labSurfaces").is_hidden()
    assert sum(layers["plantCounts"].values()) == layers["spotCounts"]["plants"]
    assert len(page.locator("#labLayers .lab-key").all()) == 5
    click("#labOnly")
    assert state()["isolated"] and state()["counts"] == start["counts"]
    click("#labSpots button:nth-child(3)")
    near = state()
    assert near["spot"] == 2 and near["plantDetail"]
    assert sum(near["plantCounts"].values()) == near["spotCounts"]["plants"]
    if not phone:
        page.screenshot(path=QA / "lab-reflection.png")
    click("#labReset")
    assert not state()["isolated"] and state()["spot"] == 0 and not state()["plantDetail"]
    # Use the real texture masks in the browser. Check that each view
    # still reflects the plant parts promised by the button.
    for area, expected in [("arts", ("ground","shrubs")), ("link", ("shrubs",)), ("lrc", ("flowers",))]:
        click("[data-area="+area+"]")
        click("#labPlantExample")
        example = state()
        assert example["mode"] == "eye" and example["first"] == "selected"
        assert example["isolated"] and example["plantDetail"] and not example["spot"]
        assert all(example["plantCounts"][k] > 0 for k in expected), example
        for name in ("date","minute","speed","dots","guides"):
            assert example["settings"][name] == start["settings"][name]
        if area == "lrc":
            page.screenshot(path=QA / ("lab-blossoms-phone.png" if phone else "lab-blossoms.png"))
        click("#labReset")
    assert state()["zone"] == "lake"
    if not phone:
        page.screenshot(path=QA / "lab-lrc.png")
        for slider, value in [("pitch", -65), ("distance", 20)]:
            page.locator("#lab-"+slider).evaluate("""(e, v) => {
                e.value = v
                e.dispatchEvent(new Event('input', {bubbles:true}))
            }""", value)
        assert page.locator("#labRun").is_disabled()
        assert page.locator("#labBlocked").is_visible()
        click("#labClear")
        assert state()["first"] == "selected"
        click("#labReset")
        for zone in ("court", "stair", "roof", "lake"):
            page.select_option("#labZone", zone)
            assert state()["zone"] == zone
    click("#labHold")
    click("[data-area=link]")
    assert state()["zone"] == "deck" and state()["held"]
    if not phone:
        page.screenshot(path=QA / "lab-bridge.png")
        for zone in ("teaching", "block", "base", "landing", "deck"):
            page.select_option("#labZone", zone)
            assert state()["zone"] == zone
    click("#lab-dots")
    click("[data-eye=inspect]")
    assert state()["settings"]["dots"] and state()["mode"] == "inspect"
    click("#labPlus")
    page.locator("#lab-steer").evaluate("""e => {
        e.value = 12
        e.dispatchEvent(new Event('input', {bubbles:true}))
    }""")
    click("#labRun")
    page.wait_for_function(STATUS + ".study.finished")
    assert state()["settings"]["steer"] == 12
    if not phone:
        def download():
            with page.expect_download() as saved:
                click("#labSave")
            return json.loads(saved.value.path().read_text(encoding="utf8"))

        def upload(doc):
            page.set_input_files("#labFile", {
                "name": "trial.json", "mimeType": "application/json", "buffer": json.dumps(doc).encode()
            })

        doc = download()
        assert doc["simulationOnly"] and "visits" not in doc
        assert doc["format"] == "bnbu-window-simulation/2"
        assert [v["fraction"] for v in doc["trials"][0]["approach"]] == [0, .5, .9]
        assert "glintMinutesFromStart" in doc["trials"][0]["day"]
        a, b = doc["trials"]
        assert a["pane"]["zone"] == "lake" and b["pane"]["zone"] == "deck"
        assert len(b["headings"]) == 25 and b["flight"]["outcome"] == state()["first"]
        key = b["pane"]["id"]
        original = b["flight"].copy()
        b["flight"]["seconds"] = -123
        click("#labReset")
        assert not state()["held"]
        upload(doc)
        page.wait_for_function(STATUS + ".study.held")
        assert state()["id"] == key and state()["settings"] == b["settings"]
        assert download()["trials"][1]["flight"] == original
        valid = state()
        doc["asset"] = "0"*64
        upload(doc)
        page.wait_for_function("""/Choose a simulation|请选择同一校园/.test(
            document.querySelector('#labMsg').textContent)""")
        assert state() == valid
        page.keyboard.press("Escape")
    else:
        click("#labExit")
    after = page.evaluate(STATUS)
    assert after["study"] is None
    assert all(before[k] == after[k] for k in ("station", "visits", "lens", "walk", "lang"))
    assert max(abs(a-b) for a,b in zip(before["view"], after["view"])) < .001


def classrooms(page, phone=False):
    """Search and the T7 card must agree on the upper gallery landing."""
    cameras = json.loads((GENERATED / "campus.json").read_bytes())["cameras"]
    for number in ("404", "403"):
        key = "door" + number
        frames = page.evaluate(STATUS)["frames"]
        if number == "404":
            page.click("#query")
            page.fill("#query", "T7-" + number)
            page.press("#query", "Enter")
        else:
            query(page, "T7", "T7")
            page.click(f'#details [data-action="approach-{key}"]')
        page.wait_for_function(
            "k=>{const s=window.__CAMPUS__.status;return s.station===k && s.walk && !s.flying}",
            arg=key)
        s = page.evaluate(STATUS)
        target = cameras[key]["portrait" if phone else "view"]
        assert all(abs(a-b) < .02 for a,b in zip(s["view"][:3], target[:3])), s["view"]
        assert s["study"] is None and s["visits"] == 0
        page.wait_for_function("prev=>window.__CAMPUS__.status.frames>prev", arg=frames)
        mode = "phone" if phone else "desktop"
        page.screenshot(path=QA / f"{mode}-{key}.png")
        page.click("#brand")
    # The link is local to the document and never starts the window experiment.
    page.evaluate("location.hash='view=door404'")
    page.wait_for_function(STATUS + ".station==='door404'")
    assert page.evaluate(STATUS)["walk"]
    page.evaluate("location.hash=''")
    page.wait_for_function(STATUS + ".station==='lake'")
    assert not page.evaluate(STATUS)["walk"]


def desktop(browser):
    page, errors = open_page(browser, 1232, 768)
    start = page.evaluate(STATUS)
    page.screenshot(path=QA / "desktop.png")
    classrooms(page)
    study(page)
    compare(page)
    inspection(page)
    page.click("#choose")
    assert page.locator("#stations [data-camera]").count() >= 21
    if (ATLAS / "views/lake.jpg").exists():
        assert page.locator("#stations img").count() == page.locator("#stations [data-camera]").count()
    page.press("body", "Escape")
    page.click("#next")
    assert page.evaluate(STATUS)["station"] == "aerial"
    page.click("#previous")
    assert page.evaluate(STATUS)["station"] == "lake"
    query(page, "P2_LRC_LAB_COMPLEX", "IAS")
    page.click("#details summary")
    assert page.locator("#details a").count() >= 4
    query(page, "学习资源中心", "LRC")
    page.click('#details [data-action="walk"]')
    assert page.evaluate(STATUS)["walk"]
    before = page.evaluate(STATUS)["view"]
    page.keyboard.down("w")
    page.wait_for_function("v=>window.__CAMPUS__.status.view[1]!==v[1]", arg=before)
    page.keyboard.up("w")
    page.screenshot(path=QA / "walking.png")
    page.click("#walk")
    page.click("#all")
    assert page.evaluate(STATUS)["station"] == "overview"
    page.screenshot(path=QA / "overview.png")
    page.click("#growMap")
    page.wait_for_selector("#locator.large")
    page.press("body", "Escape")
    page.click("#options")
    page.click('[data-light="2"]')
    page.click('[data-layer="drawLabels"]')
    page.click('[data-layer="plans"]')
    assert not page.evaluate(STATUS)["plans"]
    page.click('[data-quality="balanced"]')
    page.click("#options")
    assert page.evaluate(STATUS)["mood"] == 2
    page.click("#brand")
    page.screenshot(path=QA / "dusk.png")
    page.click("#options")
    page.click('[data-light="0"]')
    page.click('[data-layer="drawLabels"]')
    page.click("#options")
    page.click("#lang")
    assert page.evaluate(STATUS)["lang"] == "zh"
    page.click("#help")
    has_research = page.locator('html[data-research]').count()
    assert page.locator('a[href="research.html"]').count() == has_research
    if has_research:assert (PACKAGE / "research.html").is_file()
    page.click("#lang")
    page.click("#brand")
    # Pressing Escape after search must restore keyboard navigation.
    page.keyboard.press("/")
    assert page.locator("#query").evaluate("e=>document.activeElement===e")
    page.fill("#query", "T4")
    page.keyboard.press("Enter")
    assert page.evaluate(STATUS)["site"] == "T4"
    page.press("body", "Escape")
    page.click("#brand")
    start["visitSurface"] = test_records(page)
    assert not errors, errors
    page.context.close()
    return start


def phone(browser):
    page, errors = open_page(browser, 393, 852, phone=True, locale="zh-CN", block_storage=True)
    start = page.evaluate(STATUS)
    assert start["lang"] == "zh" and start["quality"] == "balanced"
    page.screenshot(path=QA / "phone.png")
    classrooms(page, phone=True)
    study(page, phone=True)
    compare(page, phone=True)
    inspection(page,phone=True)
    page.tap("#choose")
    page.tap('[data-camera="ring"]')
    assert page.evaluate(STATUS)["station"] == "ring"
    page.tap("#all")
    page.screenshot(path=QA / "phone-overview.png")
    page.tap("#brand")
    query(page, "T4", "T4")
    box = page.locator("#details").bounding_box()
    assert box["y"] > 350 and box["y"] + box["height"] <= 852
    page.screenshot(path=QA / "phone-details.png")
    page.tap('#details [data-action="walk"]')
    page.wait_for_selector("#joystick")
    before = page.evaluate(STATUS)["view"]
    cdp = page.context.new_cdp_session(page)
    stick = page.locator("#joystick").bounding_box()
    x, y = stick["x"] + 46, stick["y"] + 22
    cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x, "y": y}]})
    page.wait_for_function("v=>window.__CAMPUS__.status.view[1]!==v[1]", arg=before)
    cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
    page.tap("#brand")
    page.tap("#lang")
    pin_glass(page)
    assert "Storage" in page.inner_text("#overlay")
    fill_visit(page)
    saved = export_notes(page)["visits"]
    assert len(saved)==1 and saved[0]["finish"]=="glass", saved[0]["finish"]
    start["visitSurface"] = saved[0]["finish"]
    assert not errors, errors
    page.context.close()
    return start


def sightlines(browser):
    """Estimate how much of each frame is visibly part of the chosen site."""
    scene=json.loads((GENERATED/"campus.json").read_bytes())
    page=browser.new_page(offline=True)
    page.set_content('<input type="file">')
    page.add_script_tag(path=ATLAS.parent/"dist/sightlines.js")
    page.set_input_files("input", GENERATED / scene["model"]["file"])
    result=page.evaluate("scene=>window.sightlines(scene)",scene)
    page.context.close()
    report=dict(asset=scene["model"]["sha256"],resolution=[168,100],unit="percent of frame",sites=result)
    (QA/"sightlines.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf8")
    failures={k:v for k,v in result.items() if min(v.values())<1}
    print(len(result)*2,"building views checked")
    assert not failures,failures


def degraded(browser):
    for key, script, warning in [
        ("gzip", "window.DecompressionStream=undefined", "compressed offline model"),
        ("webgl", """const normal=HTMLCanvasElement.prototype.getContext
        HTMLCanvasElement.prototype.getContext=function(k,...args){
            return k.startsWith('webgl')?null:normal.call(this,k,...args)
        }""", "WebGL 2")
    ]:
        page=browser.new_page(offline=True,locale="en-US",viewport={"width":1040,"height":678},accept_downloads=True)
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.add_init_script(script)
        sample='{"format":"bnbu-field-visits/1","visits":[]}'
        page.add_init_script("localStorage.setItem('bnbu.field.visits.v1',"+json.dumps(sample)+")")
        page.goto((PACKAGE/"index.html").as_uri(),wait_until="domcontentloaded")
        page.wait_for_function("window.__CAMPUS__?.error")
        assert warning in page.inner_text("#loading"),(key,page.inner_text("#loading"),page.evaluate("window.__CAMPUS__.error"))
        page.wait_for_selector(".static-grid img")
        assert page.locator(".static-grid img").count()>=27
        page.wait_for_function("[...document.querySelectorAll('.static-grid img')].every(im=>im.complete&&im.naturalWidth>0)")
        with page.expect_download() as event:
            page.click("#recover")
        assert event.value.path().read_text(encoding="utf8")==sample
        assert not errors,errors
        if key=="webgl":page.screenshot(path=QA/"fallback.png")
        page.context.close()
    print("Offline recovery, WebGL and gzip fallback passed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--channel", help="Use a locally installed browser such as msedge")
    parser.add_argument("--task", choices=("views", "renders", "study", "check", "phone", "desktop", "sightlines", "degraded"), default="check")
    args = parser.parse_args()
    QA.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = launch(pw, args.channel)
        if args.task == "study":
            page, errors = open_page(browser, 1366, 854)
            study(page)
            assert not errors, errors
            print("Window lab passed with the offline viewer")
            page.close()
        elif args.task=="degraded":
            degraded(browser)
        elif args.task=="sightlines":
            sightlines(browser)
        elif args.task in ("views", "renders"):
            captures(browser, args.task == "views")
        else:
            results = {}
            for name, task in [("desktop", desktop), ("phone", phone)]:
                if args.task in (name, "check"):
                    print("Checking", name, flush=True)
                    results[name] = task(browser)
                    print(name, "passed", results[name], flush=True)
            if args.task == "check":
                degraded(browser)
                (QA / "browser.json").write_text(json.dumps(results, indent=2), encoding="utf8")
        browser.close()


if __name__ == "__main__":
    main()
