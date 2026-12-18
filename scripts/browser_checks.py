"""Exercise the built site in the three Playwright engines and save evidence."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
from threading import Thread

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "frontend/dist"


class Site(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path.split("?")[0] in ("/iglesias", "/vida-espiritual") or self.path.startswith("/vida-espiritual/"):
            self.path = "/index.html"
        super().do_GET()

    def log_message(self, *args):
        pass


def test_browser(engine, name, base, evidence):
    kwargs = {}
    if name == "chromium" and os.getenv("CHROMIUM_EXECUTABLE"):
        kwargs["executable_path"] = os.environ["CHROMIUM_EXECUTABLE"]
    browser = engine.launch(**kwargs)
    results = []
    try:
        for width, height in [(390, 844), (768, 1024), (1440, 900)]:
            ctx = browser.new_context(viewport={"width": width, "height": height},
                                      timezone_id="Asia/Tokyo", has_touch=width < 1000)
            page = ctx.new_page()
            errors = []
            page.on("pageerror", lambda err: errors.append(str(err)))
            page.clock.install(time="2026-12-16T05:45:00Z")
            page.goto(base)
            expect(page.get_by_role("heading", level=1)).to_be_visible()
            page.get_by_text("Apariencia", exact=True).click()
            colors, decor = page.get_by_role("checkbox").all()
            expect(colors).not_to_be_checked()
            expect(decor).not_to_be_checked()
            decor.check()
            expect(colors).not_to_be_checked()
            page.reload()
            page.get_by_text("Apariencia", exact=True).click()
            expect(decor).to_be_checked()
            colors.check()
            decor.uncheck()
            expect(colors).to_be_checked()
            decor.check()
            page.get_by_text("Apariencia", exact=True).click()
            for sunday, count in [("2026-11-29", 1), ("2026-12-06", 2), ("2026-12-13", 3), ("2026-12-20", 4)]:
                page.clock.set_system_time(sunday+"T12:00:00Z")
                page.reload()
                expect(page.locator('.festive-scene path[fill="#ffd48a"]')).to_have_count(count)
            if width == 390:
                page.screenshot(path=str(evidence / (name+"-adviento.png")))
            page.goto(base+"/iglesias")
            first_card = page.locator("article.result").first
            expect(first_card.get_by_text("Horarios de misa", exact=True)).to_be_visible()
            expect(first_card.locator("details[open] p").first).to_be_visible()
            page.goto(base+"/iglesias?tipo=confesion")
            expect(page.get_by_role("heading", name="Parroquia San Benito")).to_be_visible()
            expect(page.get_by_role("heading", name="Parroquia San Juan de la Cruz")).to_be_visible()
            page.get_by_label("Servicio", exact=True).select_option("adoracion")
            expect(page.get_by_role("heading", name="Oratorio Divina Misericordia")).to_be_visible()
            page.get_by_role("button", name="Limpiar filtros").click()
            expect(page.get_by_label("Servicio", exact=True)).to_have_value("")
            page.get_by_label("Buscar en el directorio").fill("ilobasco")
            expect(page.get_by_role("heading", name="Parroquia San Miguel Arcángel")).to_be_visible()
            assert "google.com/maps" in page.get_by_text("Buscar en Google Maps").first.get_attribute("href")
            assert "wa.me/?text=" in page.get_by_text("Compartir por WhatsApp").first.get_attribute("href")
            if width == 390:
                page.screenshot(path=str(evidence / (name+"-directorio.png")))
            for route in ["tiempos", "rosario", "santos", "oraciones", "navidad", "adoracion", "confesion"]:
                page.goto(base+"/vida-espiritual/"+route)
                expect(page.get_by_role("link", name="Regresar")).to_be_visible()
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (width, route)
            page.goto(base + "/iglesias?tipo=misa")
            page.get_by_role("button", name="Misas de hoy").click()
            expect(page.get_by_label("Día de misa")).to_have_value("domingo")
            page.add_script_tag(path=str(ROOT/"frontend/node_modules/axe-core/axe.min.js"))
            violations = page.evaluate("""async () => (await axe.run(document, {runOnly: ['wcag2a','wcag2aa','wcag21aa']})).violations.map(v=>({id:v.id, impact:v.impact, target:v.nodes[0].target}))""")
            assert not errors, errors
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            results.append(dict(engine=name,width=width,height=height,axe=violations))
            ctx.close()
    finally:
        browser.close()
    return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--engine", choices=["chromium","firefox","webkit"], required=True)
    parser.add_argument("--evidence", type=Path, required=True)
    args = parser.parse_args()
    args.evidence.mkdir(parents=True, exist_ok=True)
    server = ThreadingHTTPServer(("127.0.0.1",0), partial(Site,directory=str(DIST)))
    Thread(target=server.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as pw:
            rows = test_browser(getattr(pw,args.engine),args.engine,
                                "http://127.0.0.1:"+str(server.server_port),args.evidence)
        (args.evidence/(args.engine+".json")).write_text(json.dumps(rows,indent=2))
        print(rows)
        assert not any(r["axe"] for r in rows), "Revisar hallazgos de accesibilidad"
    finally:
        server.shutdown()


if __name__ == "__main__":
    main()
