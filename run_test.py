import os
import subprocess
import shutil
import sys

if os.path.exists(".repo"):
    shutil.rmtree(".repo")

python_cmd = os.path.join(".venv", "Scripts", "python.exe")
if not os.path.exists(python_cmd):
    # fallback if venv missing for some reason
    python_cmd = sys.executable

def run(cmd):
    print(f"\n\033[96m$ vcs {cmd}\033[0m")
    subprocess.run(f"{python_cmd} main.py {cmd}", shell=True)

run("init")

with open("file.txt", "w", encoding="utf-8") as f:
    f.write("Hello root file\n")
    
os.makedirs("src", exist_ok=True)
with open("src/utils.py", "w", encoding="utf-8") as f:
    f.write("def foo():\n    pass\n")

run("add file.txt src/utils.py")
run("status")
run("--debug commit -m \"Initial commit\"")

with open("file.txt", "w", encoding="utf-8") as f:
    f.write("Hello modified root file!\n")
    
run("diff file.txt")

with open("src/new.py", "w", encoding="utf-8") as f:
    f.write("print('Hello from new')\n")
run("add file.txt src/new.py")

run("--debug commit -m \"Second commit\"")

run("log")
