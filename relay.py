import json, subprocess, time, os
seen = ""
INSTANCE = os.environ.get("INSTANCE_ID", "")
end = time.time() + 21200
open("resp.json", "w").write(json.dumps({"id": "", "results": []}))
subprocess.run(["git","add","-f","resp.json"]); subprocess.run(["git","commit","-q","-m","init resp"]); subprocess.run(["git","push","-q","origin","HEAD:main"])
while time.time() < end:
    subprocess.run(["git", "fetch", "-q", "origin"])
    subprocess.run(["git", "reset", "-q", "--hard", "origin/main"])
    if os.path.exists("cmd.json"):
        try:
            c = json.load(open("cmd.json"))
        except Exception:
            c = {}
        cid = str(c.get("id", ""))
        inst = str(c.get("instance", ""))
        if cid and cid != seen and inst in ("", "*", INSTANCE):
            items = c.get("items") or [c]
            res = []
            for it in items:
                if it.get("sleep"):
                    time.sleep(float(it["sleep"]))
                args = ["curl", "-sS", "-m", str(it.get("timeout", 25)), "-o", "resp.body", "-w", "%{http_code}", "-X", it.get("method", "POST"), it["url"]]
                for k, v in (it.get("headers") or {}).items():
                    args += ["-H", "%s: %s" % (k, v)]
                if it.get("body") is not None:
                    args += ["--data-binary", it["body"]]
                r = subprocess.run(args, capture_output=True, text=True)
                try:
                    body = open("resp.body", "rb").read()[:40000].decode("utf-8", "replace")
                except Exception:
                    body = ""
                res.append({"tag": it.get("tag",""), "code": r.stdout.strip(), "err": r.stderr[-200:], "body": body})
            seen = cid
            open("resp.json", "w").write(json.dumps({"id": cid, "results": res}))
            subprocess.run(["git", "add", "-f", "resp.json"])
            subprocess.run(["git", "commit", "-q", "-m", "r " + cid])
            p = subprocess.run(["git", "push", "-q", "origin", "HEAD:main"], capture_output=True, text=True)
            if p.returncode != 0:
                subprocess.run(["git", "pull", "-q", "--rebase", "origin", "main"])
                subprocess.run(["git", "push", "-q", "origin", "HEAD:main"])
    time.sleep(2)
