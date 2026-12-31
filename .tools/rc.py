#!/usr/bin/env python3
"""Run a command on the remote server over SSH through the local HTTP proxy."""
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


cmd = sys.argv[1]
timeout = float(sys.argv[2]) if len(sys.argv) > 2 else 120.0

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect(HOST, port=PORT, username=USER, password=PWD, sock=tunnel_sock(HOST, PORT),
          timeout=25, allow_agent=False, look_for_keys=False, banner_timeout=40)
c.get_transport().set_keepalive(15)
si, so, se = c.exec_command(cmd, timeout=timeout)
out = so.read().decode("utf-8", "replace")
err = se.read().decode("utf-8", "replace")
rc = so.channel.recv_exit_status()
sys.stdout.write(out)
if err.strip():
    sys.stdout.write("\n--- STDERR ---\n" + err)
print(f"\n[exit={rc}]")
c.close()
