#!/usr/bin/env python3
"""Local Spark-X2.6 ticket triage. CPU only, temperature 0, JSON out per ticket."""
import csv, json, pathlib, re, sys, time

ROOT = pathlib.Path(__file__).resolve().parent.parent

CATS = ["billing", "account", "technical", "feature_request", "other"]
URGS = ["critical", "high", "normal", "low"]

PROMPT = """You triage support tickets for a small SaaS. Reply with ONE JSON object only, no markdown.
Fields: "category" one of {cats}; "urgency" one of {urgs};
"suggested_action" short imperative phrase; "needs_review" true if context is missing or urgency cues conflict;
"reason" one short sentence.
Urgency guide: critical = service down, revenue blocked, security access, account suspended.
high = user blocked or money wrong but workaround may exist. normal = real issue, not blocking. low = question, cosmetic, feature wish.
Ignore shouting words like URGENT/CRITICAL if the content says no rush or is trivial.

Ticket subject: {subject}
Ticket body: {body}
JSON:"""

import os, urllib.request, platform
OUT=pathlib.Path(sys.argv[1])
profile=sys.argv[2] if len(sys.argv)>2 else "base"
if profile!="base":
    PROMPT=(ROOT/"src/policy.txt").read_text(encoding="utf-8")
def parse(text):
    try:
        obj=json.loads(text)
        if not isinstance(obj,dict) or set(obj)!={"category","urgency","suggested_action","needs_review","reason"}:return
        if obj["category"] not in CATS or obj["urgency"] not in URGS or type(obj["needs_review"]) is not bool:return
        if all(isinstance(obj[k],str) and obj[k].strip() for k in ("suggested_action","reason")):return obj
    except ValueError:pass

def save(filename,data):
    target=OUT/filename
    tmp=target.with_suffix(".tmp")
    tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf-8")
    # A live Windows reader may briefly hold the previous file without FILE_SHARE_DELETE.
    for attempt in range(41):
        try:
            tmp.replace(target)
            return
        except PermissionError:
            if attempt==40:raise
            time.sleep(0.05)

def main():
    source=ROOT/"data"/("vn.csv" if profile=="vn" else "tickets.csv")
    with source.open(encoding="utf-8-sig",newline="") as f:
        rows=[{k:r[k] for k in ("ticket_id","subject","body")} for r in csv.DictReader(f)]
    doc=dict(profile=profile,python=platform.python_version(),temperature=0,max_tokens=220,enable_thinking=False,rows=[])
    client=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    start=time.perf_counter()
    for r in rows:
        prompt=PROMPT.format(cats=CATS,urgs=URGS,subject=r["subject"],body=r["body"] or "(empty)")
        attempts=[]
        t=time.perf_counter()
        for i in range(2):
            payload=dict(model=os.environ["SPARK_ID"],messages=[dict(role="user",content=prompt+("\nReturn valid JSON only." if i else ""))],temperature=0,max_tokens=220,chat_template_kwargs={"enable_thinking":False})
            req=urllib.request.Request(os.environ["SPARK_URL"]+"/chat/completions",data=json.dumps(payload).encode(),headers={"Authorization":"Bearer "+os.environ["SPARK_KEY"],"Content-Type":"application/json"})
            with client.open(req,timeout=180) as resp:res=json.load(resp)
            choice=res["choices"][0]
            raw=choice["message"].get("content") or ""
            obj=parse(raw)
            attempts.append(dict(raw=raw,finish=choice["finish_reason"],usage=res.get("usage"),timings=res.get("timings"),valid=bool(obj)))
            if obj:break
        dt=time.perf_counter()-t
        if not obj:obj=dict(category="other",urgency="normal",suggested_action="Human triage",needs_review=True,reason="Invalid output after retry")
        doc["rows"].append({**r,**obj,"prompt":prompt,"attempts":attempts,"latency_s":dt})
        print(r["ticket_id"],obj["category"],obj["urgency"],obj["needs_review"],round(dt,3),flush=True)
        doc["wall_s"]=time.perf_counter()-start
        save("classifications.json",doc)
if __name__=="__main__":main()


