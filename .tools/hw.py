import base64, socket, sys, time, paramiko
def tunnel():
    s=socket.create_connection(("127.0.0.1",18080),timeout=15)
    s.sendall(b"CONNECT 139.9.55.234:22 HTTP/1.1\r\nHost: 139.9.55.234:22\r\n\r\n")
    buf=b""
    while b"\r\n\r\n" not in buf:
        c=s.recv(1)
        if not c: raise RuntimeError("closed")
        buf+=c
    return s
t=paramiko.Transport(tunnel()); t.banner_timeout=30; t.start_client(timeout=30)
t.auth_password("root","1472580369Qq@")
b=base64.b64encode(open(sys.argv[1]).read().encode()).decode()
ch=t.open_session(); ch.settimeout(int(sys.argv[2]) if len(sys.argv)>2 else 300)
ch.exec_command("python3 -c \"import base64;exec(base64.b64decode('%s'))\""%b)
out=b""
while True:
    if ch.recv_ready(): out+=ch.recv(65536)
    elif ch.recv_stderr_ready(): out+=ch.recv_stderr(65536)
    elif ch.exit_status_ready(): break
    else: time.sleep(0.05)
print(out.decode(errors="replace"))
t.close()
