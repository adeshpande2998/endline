import json,re,csv
rt=json.load(open('runtime_keys.json'))
def sec_of(where):
    m=re.match(r'(\w+):(\d+):([\w]+)/?(.*)',where); mode,i,sid,key=m.groups()
    if sid=="info":
        if key.startswith("tb_") or key in("next_task","tb_first"): pass
        if key.startswith("tb_"): return "Toy Box: story, instructions, practice"
        if key.startswith("ef_"): return "Tapping task: instructions"
        if key=="next_task": return "Between activities"
        if key in("tb_welcome",): return "Opening pages"
        return "Dal shop: instructions and examples"
    return {"tb_check":"Toy Box: quick checks","tb_block_start":"Toy Box: start of a round","tb_trial":"Toy Box: pictures","tb_prior":"Toy Box: practice note","tb_digits_show":"Toy Box: number task","tb_digits_recall":"Toy Box: number task","tb_done":"Toy Box: end","effort_task":"Tapping task","effort_end":"Tapping task","pl_slider":"Dal shop: item pages","pl_comprehension":"Dal shop: understanding questions","pl_item_intro":"Dal shop: item pages","pl_choice":"Dal shop: choices","pl_demo_draw":"Dal shop: example draw","pl_quiz":"Dal shop: understanding questions"}.get(sid,"Other")
# opening pages: first 10 info steps
rows=[];seen=set()
def keep(t): return len(t.strip())>=2 and re.search(r'[A-Za-z]{2}',t)
for t,w in rt.items():
    if not keep(t) or t in seen: continue
    seen.add(t)
    sec=sec_of(w)
    if w.endswith("tb_welcome") or re.search(r':(\d|10):info/',w) and w.startswith("slider:") and int(w.split(":")[1])<=9: sec="Opening pages"
    rows.append((t,sec,int(w.split(":")[1]) + (1000 if w.startswith("choices") else 0)))
rows.sort(key=lambda r:r[2])
static=[
("Parent's phone: start / sending",["Welcome","Your ID","This phone already has a finished session for this ID.","Start","This link does not work","Please ask the enumerator for a new code.","Carry on?","An activity for ID {pid} is not finished.","Carry on","Not sent yet","Your answers are saved on this phone but have not been sent yet. Please connect to the internet (ask the enumerator for their hotspot) and press the button.","Check internet and send","Checking the internet...","Sending...","Sent. Thank you!","Still not sent. Please try again with a connection.","This activity is finished. You can close this page.","No internet connection. Please connect to wifi or a hotspot and press the button again.","Sending your answers...","Your answers are saved on this phone. Please tell the enumerator.","Probably sent","Please show this to the enumerator before you close the page.","Sent","Your answers have been sent. Thank you! You can close this page.","Not sent yet. Your answers are saved on this phone. Please keep this page open and ask the enumerator to share their hotspot. Then press the button.","A new version is available.","You can finish this participant first. Nothing is lost if you update now.","Update now"]),
("Final thank-you screen",["Thank you","This part is finished.","This part is finished. Please give the tablet to the enumerator.","The tablet picked its own price: {p}.","You might get the item. If you do, you pay {p} and you keep {k} ({g} g) of dal.","If you do not, you keep all {k} ({g} g) of dal.","The tablet has picked one of the items. We do not say which one.","This price is the same as or less than what you pushed for that item. So you get one item.","You pay {p}, and you keep {k} ({g} g) of dal.","We will contact you in March to tell you which item, and to give your winnings.","This price is more than what you pushed for that item. So you get no item this time.","You keep all {k} ({g} g) of dal.","We will contact you in March to give your winnings."]),
("Toy Box: other screens",["Not right","Please ask the enumerator if anything is unclear.","Note: the group of boxes changes!","Three groups of 10 boxes. Each square is one box.","The tablet picks one box."]),
("Dal shop: other screens",["{n} packet","Play","The tablet's price is the same as your price, so you pay the tablet's price and you get the item.","The tablet's price is less than your price, so you pay the tablet's price and you get the item.","The tablet's price is more than your price, so you keep all your dal.","You get no item.","({g} g of dal)","Touch the bottom rows to push a packet across","Touch the top rows to pull a packet back","Next you push across the dal you would give for it.","Did you understand?","Tablet's price same or less than yours","You get the item","Tablet's price more than yours","No item. You keep all your dal","In the real part, the tablet does this once, with your real prices.","Your dal, and the item if you get one, will be given to you in March, together with your other earnings.","If yes, next we will check your understanding with a few questions.","If not, we will show the explanation again.","Not yet, show me again","Yes, check my understanding","You pushed {n} packets for it.","It picked the price of {p} packets, and at this price you chose to TAKE it.","It picked the price of {p} packets, and at this price you chose to KEEP your dal.","So you get the {item}, and you keep {k} packets of dal.","So you get no {item}, and you keep all {k} packets.","Only this one choice counts. Your other choices do not count.","You pushed 6 packets. The tablet picks the price 9. What happens?","I get the item and I pay 9 packets","I get no item, and I keep all my dal","I get the item for free","How many of the items are really paid?","What is the best way to answer?","Push exactly what I would truly give","Push as little as possible","Push all the packets","When will you get the dal and the item?","Today","In March","Never","The tablet picks a choice where you chose KEEP. What happens?","I get no item and I keep all my dal","I get the item and I give some dal packets","I get nothing at all","When does the tablet pick the one choice?","Before I choose","At the end, after all my choices","After each choice","Everything correct.","Please ask the enumerator if anything is not clear."]),
]
for sec,L in static:
    for t in L:
        if t not in seen: seen.add(t);rows.append((t,sec,9999))
old={"Begin":("शुरू करें","सुरू करा"),"Next":("आगे","पुढे"),"Play":("फिर से सुनें","पुन्हा ऐका"),"MORE RED":("लाल ज़्यादा","लाल जास्त"),"MORE BLUE":("नीला ज़्यादा","निळे जास्त"),"Take it":("लेना है","घ्यायचे आहे"),"Keep my dal":("दाल रखूँगा","डाळ ठेवतो")}
inpic={"MARCH","DAL","MORE RED","MORE BLUE","More red","More blue","Which","group?","What is","inside?","or","1500 red","1500 blue","30 boxes","55 red","45 blue","55 blue","45 red","— 15 boxes","7 more red","3 more blue","5 more red","5 more blue","Group 1:","Group 2:","Group 3:","+1 point!","end of the school year","Rs 1","Rs 4","+ Rs 5","Tablet's price","Your price","Packets you give","Packets you keep","Tablet's price: {p}","Your price: {p}","Before","Now","Real","Practice","Clear","Done"}
out=[]
for n,(t,sec,_) in enumerate(rows,1):
    notes=[]
    if re.search(r'\{\w+\}',t): notes.append("Contains {blanks} that the app fills in (a number or a word). Keep each {blank} exactly as written, and put it where it belongs in your sentence.")
    if "**" in t or re.search(r'(?<!\*)\*(?!\*)',t): notes.append("Keep the ** (bold) or * (italic) marks around the same words.")
    if t in("{n} packet","{n} packets"): notes.append("Singular / plural. {n} is the number.")
    if t in inpic: notes.append("Short label inside a picture; keep it as short as you can.")
    if t in("Which","group?","What is","inside?"): notes.append("Two-line label inside a picture: this is one line of two (Which / group?, What is / inside?).")
    h,m=old.get(t,("",""))
    if h: notes.append("Draft Hindi and Marathi written by Claude. Please check.")
    out.append([f"S{n:03d}",t,h,m,sec,"  ".join(notes)])
w=csv.writer(open('strings_for_translation.csv','w',newline='',encoding='utf-8-sig'))
w.writerow(["id","english","hindi","marathi","where_it_appears","note"]);w.writerows(out)
print(len(out))
import collections;print(collections.Counter(r[4] for r in out))
