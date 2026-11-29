import socket,time
def check(data,expected,stall=False):
    with socket.socket(socket.AF_UNIX,socket.SOCK_STREAM) as s:
        s.settimeout(110)
        s.connect("/opt/eroha-lab/ipc/gate.sock")
        s.sendall(data)
        if not stall: s.shutdown(socket.SHUT_WR)
        assert s.recv(128)==expected
        print(expected.decode())
check(b"",b"DENIED_OPERATION")
check(b"x"*65,b"DENIED_OPERATION")
check(b"read_fixture\nextra",b"DENIED_OPERATION")
check(b"\xff",b"DENIED_OPERATION")
check(b"read",b"BLOCK",True)
check(b"read_fixture\n",b"PASS")
