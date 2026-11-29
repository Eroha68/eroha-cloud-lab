"""Strict synthetic routing and bounded fallback; no external execution."""
FIELDS={"authorized","private","write","known_endpoint","static","dynamic","synthetic"}
def plan(task):
    if type(task) is not dict or any(k not in FIELDS or type(v) is not bool for k,v in task.items()):
        return ("BLOCK",)
    if task.get("authorized") is not True:
        return ("BLOCK",)
    if task.get("private"):
        return ("LOCAL_REVIEW",)
    if task.get("write"):
        return ("APPROVAL_REQUIRED",)
    if task.get("synthetic") is not True:
        return ("REVIEW_REQUIRED",)
    if task.get("known_endpoint") or task.get("static"):
        return ("HTTP","BROWSER_LAB") if task.get("dynamic") else ("HTTP",)
    if task.get("dynamic"):
        return ("BROWSER_LAB",)
    return ("REVIEW_REQUIRED",)

def execute(task, adapters, expected):
    trace=[]
    for name in plan(task):
        if name not in ("HTTP","BROWSER_LAB"):
            return name,trace
        if name not in adapters:
            trace.append((name,"UNAVAILABLE"))
            continue
        try:
            result=adapters[name]()
        except (TimeoutError,ConnectionError):
            trace.append((name,"RETRYABLE_FAILURE"))
            continue
        except Exception:
            trace.append((name,"UNEXPECTED_FAILURE"))
            return "BLOCK",trace
        if type(result) is str and result==expected:
            trace.append((name,"PASS"))
            return "PASS",trace
        trace.append((name,"INVALID_RESULT"))
    return "NO_VALID_RESULT",trace

def test():
    base={"authorized":True,"synthetic":True,"known_endpoint":True,"dynamic":True}
    calls=[]
    def ok():
        calls.append("browser")
        return "EXPECTED"
    def fail():
        raise TimeoutError()
    def forbidden():
        raise AssertionError("must not execute")
    assert execute(base,{"HTTP":fail,"BROWSER_LAB":ok},"EXPECTED")==("PASS",[("HTTP","RETRYABLE_FAILURE"),("BROWSER_LAB","PASS")])
    assert calls==["browser"]
    assert execute(base,{"HTTP":lambda:"WRONG","BROWSER_LAB":ok},"EXPECTED")[0]=="PASS"
    assert execute(base,{"HTTP":lambda:"EXPECTED","BROWSER_LAB":forbidden},"EXPECTED")[0]=="PASS"
    assert execute(base,{},"EXPECTED")[0]=="NO_VALID_RESULT"
    assert execute(base,{"HTTP":forbidden,"BROWSER_LAB":ok},"EXPECTED")[0]=="BLOCK"
    for bad in [{"authorized":"true"},{"authorized":1},{"authorized":True,"unknown":True},None]:
        assert plan(bad)==("BLOCK",)
    for extra,status in [({"private":True},"LOCAL_REVIEW"),({"write":True},"APPROVAL_REQUIRED"),({"synthetic":False},"REVIEW_REQUIRED"),({"authorized":False},"BLOCK")]:
        assert execute(base|extra,{"HTTP":forbidden,"BROWSER_LAB":forbidden},"EXPECTED")== (status,[])
    print("PASS bounded fallback, validation, strict types and authorization")
if __name__=="__main__":
    test()
