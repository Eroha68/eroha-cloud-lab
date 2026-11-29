import sys, os, subprocess
from router_v2 import execute
BASE="http://127.0.0.1:8765/"
AB="/opt/eroha-lab/node_modules/.bin/agent-browser"
def browser():
    env={"PATH":"/opt/eroha-lab:/usr/bin:/bin","HOME":"/opt/eroha-lab/home","AGENT_BROWSER_ALLOWED_DOMAINS":"127.0.0.1"}
    def run(*args):
        return subprocess.check_output([AB,"--session","integrated",*args],env=env,text=True,timeout=30)
    try:
        run("--executable-path","/usr/bin/google-chrome","open",BASE)
        return run("get","text","h1").strip()
    finally:
        run("close")
if sys.argv[1:] != ["read_fixture"]:
    sys.exit(2)
result=execute(dict(authorized=True,synthetic=True,dynamic=True),{"BROWSER_LAB":browser},"INTEGRATED_OK")
print(result)
sys.exit(0 if result[0]=="PASS" else 1)
