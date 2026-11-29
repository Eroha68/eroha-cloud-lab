import os,subprocess
home="/run/eroha-browser-crash"
env={"HOME":home,"TMPDIR":home,"PATH":"/opt/eroha-lab:/usr/bin:/bin","AGENT_BROWSER_ALLOWED_DOMAINS":"127.0.0.1"}
ab="/opt/eroha-lab/node_modules/.bin/agent-browser"
def run(*args):
    return subprocess.check_output([ab,"--session","crash",*args],env=env,text=True,timeout=30)
run("--executable-path","/usr/bin/google-chrome","open","http://127.0.0.1:8765/")
assert run("get","text","h1").strip()=="INTEGRATED_OK"
print("BROWSER_READY_BEFORE_CRASH",flush=True)
os._exit(7)
