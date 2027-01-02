import json, threading
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from playwright.sync_api import sync_playwright

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

server = ThreadingHTTPServer(("127.0.0.1", 0), Quiet)
threading.Thread(target=server.serve_forever, daemon=True).start()
with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge")
    page = browser.new_page()
    page.set_default_timeout(10000)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(f"http://127.0.0.1:{server.server_port}/docs/research.html")
    page.wait_for_selector("#results a")
    page.fill("#query","skill-creator/SKILL.md")
    page.wait_for_selector("#results article:nth-child(2)")
    titles=page.locator("#results article h2").all_text_contents()
    assert sorted(t.split(" / ")[0] for t in titles)==["anthropics/skills","camel-ai/camel","openai/skills"],titles
    page.fill("#query","")

    page.goto(page.url+"#item=archived%3A47108b8bc76e3a10906a3f3130545d6335935e3fb3f6f5872f718deea10f0e30")
    page.wait_for_selector("#results :text('ערך רגיש אפשרי הוסתר')")
    assert not page.locator("#results a[href*='commands_quarantine'],#results a[href*='deleted_commands']").count()
    page.goto(page.url.split("#")[0]+"#item=archived%3A068f7e39e00ee40db772d772174582eb7f4f46c284349933ad6bd7870778c0a7")
    page.wait_for_selector("#results :text('כתובת זהה בשדה')")
    page.locator("#results a[href*='skill%3Aagent-reach']").first.click()
    page.wait_for_selector("#results code:text-is('skill:agent-reach')")
    page.goto(page.url.split("#")[0]+"#item=archived%3A005da2b87f0cb2b0b0822b898a4af1e559c46afdd86efc3f739513f44d5adabb")
    group=page.locator("details").filter(has_text="רשומות עם תוכן זהה")
    group.locator("summary").click()
    group.locator("a").first.wait_for()
    assert group.locator("a").count()==49
    page.goto(page.url.split("#")[0]+"#item=design%3A0-3-app-relay-guide")
    page.wait_for_selector("#results a[href*='3c3NyU6deSQ']")
    page.click("#results a[href*='yt%3A3c3NyU6deSQ']")
    page.wait_for_selector("#results code:text-is('yt:3c3NyU6deSQ')")
    page.goto(page.url.split("#")[0]+"#item=skill%3Abaz-skills")
    page.wait_for_selector(".screen-note:text('מפתח סודי')")
    page.goto(page.url.split("#")[0]+"#item=package%3Apkg-grounded-writing")
    page.click("[data-route=outgoing] summary")
    page.click("[data-route=outgoing] a[href*=anti-hallucination]")
    page.wait_for_selector("#results :text('A verbal confidence score')")
    page.click("[data-route=incoming] summary")
    page.click("[data-route=incoming] a[href*=pkg-grounded-writing]")
    page.wait_for_selector("#results code:text-is('package:pkg-grounded-writing')")
    page.goto(page.url.split("#")[0]+"#item=package%3Apkg-agent-building")
    page.click("[data-route=missing] summary")
    page.wait_for_selector("[data-route=missing] code:text-is('tool:claude-code')")
    page.fill("#query","")
    page.click("[data-mode=catalog]")
    page.select_option("#category","arxiv")
    page.fill("#query","Pareto LoRA")
    page.wait_for_selector("#results a[href*='arxiv.org/abs/2606.17296v']")
    page.wait_for_selector("#results :text('44.9%')")
    page.select_option("#category","design")
    page.fill("#query","design+dark+sidebar")
    page.wait_for_selector("#results small:text('sidebar')")
    assert "dark" in page.locator("#results small").first.inner_text()
    page.select_option("#category", "prompt")
    page.fill("#query", "2d-sailing-game-prompt")
    page.wait_for_selector("#results :text('2D Sailing Game Prompt')")
    page.click("[data-mode=examples]")
    page.locator("#preview").scroll_into_view_if_needed()
    frame = page.locator("#preview").element_handle().content_frame()
    frame.click("#play")
    frame.wait_for_function("sailingState().score===1")
    frame.click("#play")
    before = frame.evaluate("sailingState()")
    assert not before["running"]
    frame.evaluate("document.querySelector('#angle').value=90")
    frame.click("#play")
    frame.wait_for_function("v=>sailingState().y>v+5",arg=before["y"])
    frame.click("#reset")
    assert frame.evaluate("sailingState()") == dict(x=70,y=275,running=False,score=0)
    page.select_option("#example-select","frontend-skill-demo")
    frame.wait_for_selector("summary")
    frame.click("summary")
    assert frame.locator("details[open]").count()
    example=json.loads(Path("data/research_examples.json").read_text(encoding="utf-8-sig"))["examples"][1]
    assert frame.locator("a").first.get_attribute("href")==example["source_url"]
    page.set_viewport_size({"width":390,"height":844})
    for target in (page,frame):
        assert target.evaluate("document.documentElement.scrollWidth<=innerWidth"),target.url
    page.select_option("#example-select","roas-preview")
    frame.wait_for_selector("#rows tr")
    def results():
        return frame.locator("#rows tr").evaluate_all("rows=>rows.map(r=>r.dataset.result)")
    assert results()==["pause","keep","keep","unknown","unknown","pause"]
    frame.locator("#limit").press("ArrowRight")
    assert results()==["pause","pause","keep","unknown","unknown","pause"]
    frame.click("#reset")
    assert frame.locator("#limit").input_value()=="150"
    assert frame.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert not errors,errors
    print("PASS archive search, wind, buoy, pause, reset, source, disclosure, mobile")
    browser.close()
server.shutdown()
