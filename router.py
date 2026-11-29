"""Synthetic routing policy; no execution or credentials."""
def route(task):
    if not task.get("authorized", False):
        return "BLOCK"
    if task.get("private", False):
        return "LOCAL_REVIEW"
    if task.get("write", False):
        return "APPROVAL_REQUIRED"
    if task.get("known_endpoint", False) or task.get("static", False):
        return "HTTP"
    if task.get("dynamic", False):
        return "BROWSER_LAB" if task.get("synthetic", False) else "REVIEW_REQUIRED"
    return "REVIEW_REQUIRED"

def test():
    cases=[
        ({}, "BLOCK"),
        ({"authorized":True,"private":True,"static":True},"LOCAL_REVIEW"),
        ({"authorized":True,"write":True,"known_endpoint":True},"APPROVAL_REQUIRED"),
        ({"authorized":True,"static":True},"HTTP"),
        ({"authorized":True,"dynamic":True,"known_endpoint":True},"HTTP"),
        ({"authorized":True,"dynamic":True,"synthetic":True},"BROWSER_LAB"),
        ({"authorized":True,"dynamic":True},"REVIEW_REQUIRED"),
        ({"authorized":True},"REVIEW_REQUIRED"),
        ({"authorized":False,"static":True},"BLOCK"),
        ({"authorized":True,"private":True,"dynamic":True,"synthetic":True},"LOCAL_REVIEW"),
    ]
    for i,(task,expected) in enumerate(cases,1):
        actual=route(task)
        assert actual==expected,(i,actual,expected)
        print("PASS",i,actual)
if __name__=="__main__":
    test()
