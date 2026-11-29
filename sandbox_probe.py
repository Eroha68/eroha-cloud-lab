import os,subprocess,pathlib,pwd
uid=pwd.getpwnam('eroha_worker').pw_uid
env={"HOME":"/opt/eroha-lab/home","PATH":"/opt/eroha-lab:/usr/bin:/bin","AGENT_BROWSER_ALLOWED_DOMAINS":"127.0.0.1"}
ab="/opt/eroha-lab/node_modules/.bin/agent-browser"
def run(*args):
    return subprocess.check_output(['/usr/bin/sudo','-u','eroha_worker','/usr/bin/env','-i',*[k+'='+v for k,v in env.items()],ab,"--session","sandboxprobe",*args],env=env,text=True,timeout=30)
try:
    run("--executable-path","/usr/bin/google-chrome","open","http://127.0.0.1:8765/")
    assert run("get","text","h1").strip()=="INTEGRATED_OK"
    url=run("get","cdp-url").strip()
    from urllib.parse import urlsplit
    parsed=urlsplit(url)
    assert parsed.scheme=="ws" and parsed.hostname in ("127.0.0.1","localhost","::1")
    js="""const w=new WebSocket(process.argv[1]); const t=setTimeout(()=>process.exit(2),5000); w.onopen=()=>w.send(JSON.stringify({id:1,method:'SystemInfo.getProcessInfo'})); w.onmessage=e=>{const m=JSON.parse(e.data);if(m.id===1){console.log(JSON.stringify(m));clearTimeout(t);w.close();}};w.onerror=()=>process.exit(3);"""
    import json
    data=json.loads(subprocess.check_output(["/usr/bin/sudo","-u","eroha_worker","/usr/bin/env","-i","PATH=/usr/bin:/bin","/opt/eroha-lab/node","-e",js,url],text=True,timeout=10))
    renderers=[p["id"] for p in data["result"]["processInfo"] if p["type"]=="renderer"]
    assert renderers
    for pid in renderers:
        status=dict(line.split(":",1) for line in pathlib.Path(f"/proc/{int(pid)}/status").read_text().splitlines() if ":" in line)
        assert int(status["Uid"].split()[0])==uid
        print("renderer",pid,"Seccomp",status["Seccomp"].strip(),"NoNewPrivs",status["NoNewPrivs"].strip())
        assert status["Seccomp"].strip()=="2"
        assert status["NoNewPrivs"].strip()=="1"
    print("PASS_CDP_RENDERER_RESTRICTIONS",len(renderers))
finally:
    run("close")
