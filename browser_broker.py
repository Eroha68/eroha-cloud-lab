import os, pwd, socket, struct, subprocess, sys
PATH="/opt/eroha-lab/ipc/gate.sock"
uid=pwd.getpwnam("eroha_client").pw_uid
with socket.socket(socket.AF_UNIX,socket.SOCK_STREAM) as server:
    server.bind(PATH)
    os.chmod(PATH,0o666)
    server.listen(4)
    server.settimeout(45)
    for _ in range(3):
        conn,_=server.accept()
        with conn:
            conn.settimeout(3)
            _,peer,_=struct.unpack("3i",conn.getsockopt(socket.SOL_SOCKET,socket.SO_PEERCRED,12))
            if peer!=uid:
                conn.sendall(b"DENIED_UID")
                continue
            data=conn.makefile("rb").readline(65)
            if data!=b"read_fixture\n":
                conn.sendall(b"DENIED_OPERATION")
                continue
            p=subprocess.run(["/usr/bin/python3","-E","-s","-B","/opt/eroha-lab/integrated_gate.py","read_fixture"],capture_output=True,timeout=90,env={"PATH":"/usr/bin:/bin"})
            conn.sendall(b"PASS" if p.returncode==0 and p.stdout==b"(\'PASS\', [(\'BROWSER_LAB\', \'PASS\')])\n" else b"BLOCK")
