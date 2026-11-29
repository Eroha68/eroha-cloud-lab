import socket,sys
with socket.socket(socket.AF_UNIX,socket.SOCK_STREAM) as s:
    s.settimeout(10)
    s.connect("/opt/eroha-lab/ipc/gate.sock")
    s.sendall(sys.argv[1].encode()+b"\n")
    s.shutdown(socket.SHUT_WR)
    result=s.recv(128).decode()
    print(result)
    assert result==sys.argv[2]
