#!/usr/bin/env python3
"""Upload a local file to the server over SFTP through the proxy tunnel."""
import sys, socket, paramiko

HOST, PORT, USER, PWD = "1.92.91.153", 22, "root", "1472580369Qq@"
PROXY = ("127.0.0.1", 18080)


def tunnel_sock(host, port):
    s = socket.create_connection(PROXY, 15)
    s.sendall(f"CONNECT {host}:{port} HTTP/1.1\r\nHost: {host}:{port}\r\n\r\n".encode())
    buf = b""
    while b"\r\n\r\n" not in buf:
        chunk = s.recv(4096)
        if not chunk:
            raise RuntimeError("proxy closed")
        buf += chunk
    if b" 200 " not in buf.split(b"\r\n")[0]:
        raise RuntimeError("proxy refused: " + buf.split(b"\r\n")[0].decode())
    return s


local, remote = sys.argv[1], sys.argv[2]
c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect(HOST, port=PORT, username=USER, password=PWD, sock=tunnel_sock(HOST, PORT),
          timeout=25, allow_agent=False, look_for_keys=False, banner_timeout=40)
t = c.get_transport()
t.set_keepalive(15)
sftp = c.open_sftp()
sftp.get_channel().settimeout(300)
sftp.put(local, remote, confirm=True)
print("uploaded", local, "->", remote, sftp.stat(remote).st_size, "bytes")
sftp.close()
c.close()
