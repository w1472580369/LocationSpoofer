import base64, socket, sys, time
import paramiko

HOST, PORT = "139.9.55.234", 22
PROXY = ("127.0.0.1", 18080)
PASS = "1472580369Qq@"


def tunnel():
    s = socket.create_connection(PROXY, timeout=15)
    s.sendall(("CONNECT %s:%d HTTP/1.1\r\nHost: %s:%d\r\n\r\n" % (HOST, PORT, HOST, PORT)).encode())
    buf = b""
    while b"\r\n\r\n" not in buf:
        c = s.recv(1)
        if not c:
            raise RuntimeError("proxy closed")
        buf += c
    return s


def connect():
    t = paramiko.Transport(tunnel())
    t.banner_timeout = 30
    t.start_client(timeout=30)
    t.auth_password("root", PASS)
    return t


def exec_python(t, code, timeout=600):
    b = base64.b64encode(code.encode()).decode()
    ch = t.open_session()
    ch.settimeout(timeout)
    ch.exec_command("python3 -c \"import base64;exec(base64.b64decode('%s'))\"" % b)
    out = b""
    while True:
        if ch.recv_ready():
            out += ch.recv(65536)
        elif ch.recv_stderr_ready():
            out += ch.recv_stderr(65536)
        elif ch.exit_status_ready():
            break
        else:
            time.sleep(0.05)
    ch.close()
    return out.decode(errors="replace")


if __name__ == "__main__":
    t = connect()
    try:
        if sys.argv[1] == "run":
            print(exec_python(t, open(sys.argv[2]).read(), int(sys.argv[3]) if len(sys.argv) > 3 else 600))
        elif sys.argv[1] == "put":
            sftp = paramiko.SFTPClient.from_transport(t)
            sftp.put(sys.argv[2], sys.argv[3])
            print("uploaded", sys.argv[3], sftp.stat(sys.argv[3]).st_size)
            sftp.close()
    finally:
        t.close()
