import sys,json
from playwright.sync_api import sync_playwright
out=sys.argv[1]; lang=sys.argv[2] if len(sys.argv)>2 else "en"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"]);pg=b.new_page(viewport={"width":412,"height":780})
    e=[];pg.on("pageerror",lambda x:e.append(str(x)))
    pg.goto("file:///home/claude/endline/index.html");pg.wait_for_timeout(500)
    ins=pg.query_selector_all("input");ins[0].fill("ABC999");ins[1].fill("ABC999");ins[2].fill("ADM")
    pg.get_by_text("Start",exact=True).first.click();pg.wait_for_timeout(1200)
    for _ in range(4):
        try: pg.get_by_text("Yes, start").first.click(timeout=2500);pg.wait_for_timeout(900)
        except Exception: break
    pg.evaluate("()=>{rng=mulberry32(12345);S.steps=buildSteps();S.cursor=0}")
    pg.evaluate(f"()=>{{S.lang='{lang}';PSEUDO={'true' if lang=='xx' else 'false'}}}")
    n=pg.evaluate("S.steps.length");res=[]
    for i in range(n):
        try:
            pg.evaluate(f"()=>{{S.cursor={i};render()}}");pg.wait_for_timeout(30)
            t=pg.evaluate("document.body.innerText")
            res.append([i,pg.evaluate(f"S.steps[{i}].id"),t])
        except Exception as ex: res.append([i,"ERR",str(ex)[:100]])
    json.dump(res,open(out,"w"),ensure_ascii=False,indent=0);print(n,e[:3])
