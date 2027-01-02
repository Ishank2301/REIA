"""Probe a local or deployed release with synthetic inputs."""
import json
import os
import subprocess
import sys
from urllib.request import Request, urlopen
from urllib.error import HTTPError

base = sys.argv[1].rstrip("/")


def query(path, data=None, status=200):
    body = json.dumps(data).encode() if data else None
    if "--protected" in sys.argv:
        args = ["vercel", "curl", path, "--deployment", base, "--token", os.environ["VERCEL_TOKEN"], "--", "--silent", "--show-error", "-w", "\n%{http_code}"]
        if data:
            args.extend(["-H", "Content-Type: application/json", "-d", body.decode()])
        result = subprocess.run(args, capture_output=True, timeout=90)
        if result.returncode:
            raise RuntimeError("Preview request failed")
        content, code = result.stdout.rstrip().rsplit(b"\n", 1)
        assert int(code) == status
    else:
        try:
            reply = urlopen(Request(base+path, data=body, headers={"Content-Type":"application/json"}), timeout=90)
        except HTTPError as err:
            reply = err
        with reply:
            assert reply.status == status, (path, reply.status)
            content = reply.read()
    if status == 200 and path.startswith("/api/"):
        return json.loads(content)
    return content


assert b"<html" in query("/").lower()
health = query("/api/health")
assert health["status"] == "ok"
data = {'price': 12, 'area': 500, 'down': 50, 'term': 5, 'rate': 0, 'growth': 0, 'rent': 100, 'cost': 200}
result = query("/api/calculate", data)
assert "₹10,000.00" in dict(result["rows"]).values()
assert result["runs"] > 0
