import os,subprocess,pathlib,pwd
uid=pwd.getpwnam('eroha_worker').pw_uid
env={"HOME":"/opt/eroha-lab/home","PATH":"/opt/eroha-lab:/usr/bin:/bin","AGENT_BROWSER_ALLOWED_DOMAINS":"127.0.0.1"}
ab="/opt/eroha-lab/node_modules/.bin/agent-browser"
def run(*args):
    return subprocess.check_output(['/usr/bin/sudo','-u','eroha_worker','/usr/bin/env','-i',*[k+'='+v for k,v in env.items()],ab,"--session","sandboxprobe",*args],env=env,text=True,timeout=30)
try:
    run("--executable-path","/usr/bin/google-chrome","open","http://127.0.0.1:8765/")
    assert run("get","text","h1").strip()=="INTEGRATED_OK"
    count=0
    protected=0
    for p in pathlib.Path("/proc").iterdir():
        if not p.name.isdigit(): continue
        try:
            status=dict(line.split(":",1) for line in (p/"status").read_text().splitlines() if ":" in line)
            if int(status["Uid"].split()[0])!=uid: continue
            args=(p/"cmdline").read_bytes().split(b"\0")
            print("worker process",p.name,status.get("Name","").strip(),"arg_count",len(args),"type_flags",[repr(a) for a in args if b"type" in a and len(a)<100],"Seccomp",status.get("Seccomp","").strip(),"NoNewPrivs",status.get("NoNewPrivs","").strip())
            assert b"--no-sandbox" not in args
            if status.get("Name","").strip()=="chrome" and status.get("Seccomp","").strip()=="2" and status.get("NoNewPrivs","").strip()=="1": protected+=1
            if not any(a.startswith(b"--type=renderer") for a in args): continue
            status=dict(line.split(":",1) for line in (p/"status").read_text().splitlines() if ":" in line)
            print("renderer",p.name,"Seccomp",status["Seccomp"].strip(),"NoNewPrivs",status["NoNewPrivs"].strip())
            assert status["Seccomp"].strip()=="2"
            assert status["NoNewPrivs"].strip()=="1"
            count+=1
        except (FileNotFoundError,ProcessLookupError): continue
    print("PROTECTED_CHROME_PROCESSES",protected)
    assert protected>0
    assert count>0
    print("PASS_RENDERER_SECCOMP_AND_NO_NEW_PRIVS",count)
finally:
    run("close")
