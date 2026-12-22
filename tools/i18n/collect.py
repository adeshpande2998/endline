import sys,json
from playwright.sync_api import sync_playwright
rec={}
def add(keys,where):
    for k in keys: rec.setdefault(k,where)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"]);pg=b.new_page(viewport={"width":412,"height":780})
    e=[];pg.on("pageerror",lambda x:e.append(str(x)))
    pg.goto("file:///home/claude/endline/index.html");pg.wait_for_timeout(500)
    ins=pg.query_selector_all("input");ins[0].fill("ABC999");ins[1].fill("ABC999");ins[2].fill("ADM")
    pg.get_by_text("Start",exact=True).first.click();pg.wait_for_timeout(1200)
    for _ in range(4):
        try: pg.get_by_text("Yes, start").first.click(timeout=2500);pg.wait_for_timeout(900)
        except Exception: break
    pg.evaluate("()=>{window.__REC=new Set()}")
    def grab(w):
        ks=pg.evaluate("()=>{const a=[...window.__REC];window.__REC.clear();return a}");add(ks,w)
    for mode in ["slider","choices"]:
        pg.evaluate(f"()=>{{CONFIG.shopMode='{mode}';rng=mulberry32(777);S.steps=buildSteps();S.cursor=0}}")
        n=pg.evaluate("S.steps.length")
        for i in range(n):
            try:
                pg.evaluate(f"()=>{{S.cursor={i};render()}}");pg.wait_for_timeout(25)
                sid=pg.evaluate(f"S.steps[{i}].id+'/'+(S.steps[{i}].meta.key||'')");grab(f"{mode}:{i}:{sid}")
                # poke feedback states: click every option/button once (non-navigating ones), then record
                for sel in [".opt",".ans"]:
                    els=pg.query_selector_all(sel)
                    for el in els[:4]:
                        try: el.click(timeout=300)
                        except Exception: pass
                        pg.wait_for_timeout(15)
                    grab(f"{mode}:{i}:{sid}:click")
                    if pg.evaluate("S.cursor")!=i: pg.evaluate(f"()=>{{S.cursor={i};render()}}")
            except Exception as ex:
                grab(f"{mode}:{i}:ERR")
    # thanks screen and demo draw with realistic state
    json.dump(rec,open("runtime_keys.json","w"),ensure_ascii=False,indent=0);print(len(rec),e[:3])
