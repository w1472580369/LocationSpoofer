import re

src = open("/opt/artex-arsenal-kit/scripts/artex_kit.py").read()
i = src.find("def sync_visibility")
print(src[i:i + 1800])
print("=== mcp update path ===")
for m in re.finditer(r'api_request\([^\n]*"/api/mcp[^\n]*', src):
    print(m.group(0))
for m in re.finditer(r'api_request\([^\n]*visibility[^\n]*', src):
    print(m.group(0))
