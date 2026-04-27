import sys
from repo.repository import Repository

def get_repo(require_init=True):
    repo = Repository()
    if require_init and not repo.is_initialized:
        print("fatal: not a vcs repository (or any of the parent directories): .repo")
        sys.exit(1)
    return repo

def init(args):
    repo = get_repo(require_init=False)
    try:
        msg = repo.init()
        print(msg)
    except FileExistsError as e:
        print(f"error: {e}")

def add(args):
    repo = get_repo()
    try:
        for file_path in args.files:
            rel_path = repo.add(file_path)
            if rel_path:
                pass # Optionally print what was added
    except FileNotFoundError as e:
        print(f"fatal: {e}")
        sys.exit(1)

def commit(args):
    repo = get_repo()
    try:
        commit_hash = repo.commit(args.message)
        print(f"[{commit_hash[:8]}] {args.message}")
    except ValueError as e:
        print(f"error: {e}")
        sys.exit(1)

def status(args):
    repo = get_repo()
    status_dict = repo.status()
    staged = status_dict.get("staged", [])
    if not staged:
        print("nothing to commit, working tree clean")
    else:
        print("Changes to be committed:")
        for f in staged:
            print(f"  modified/staged:   {f}")

def log(args):
    repo = get_repo()
    history = repo.log()
    if not history:
        print("fatal: no commits yet")
        return
        
    for commit in history:
        print(f"\033[33mcommit {commit.hash}\033[0m")
        if commit.parent_hash:
            print(f"parent {commit.parent_hash}")
        import datetime
        dt = datetime.datetime.fromtimestamp(int(commit.timestamp)).strftime('%a %b %d %H:%M:%S %Y')
        print(f"Date:   {dt}")
        print(f"\n    {commit.message}\n")

def checkout(args):
    repo = get_repo()
    try:
        repo.checkout(args.commit_hash)
        print(f"Checked out commit {args.commit_hash[:8]}")
    except ValueError as e:
        print(f"fatal: {e}")
        sys.exit(1)

def diff(args):
    repo = get_repo()
    try:
        diff_lines = repo.diff(args.file)
        if not diff_lines:
            pass # No differences
        else:
            for line in diff_lines:
                # Basic colorization for diff
                if line.startswith("+"):
                    sys.stdout.write(f"\033[32m{line}\033[0m")
                elif line.startswith("-"):
                    sys.stdout.write(f"\033[31m{line}\033[0m")
                else:
                    sys.stdout.write(line)
    except Exception as e:
        print(f"error: {e}")
        sys.exit(1)

def ui(args):
    repo = get_repo(require_init=False)
    
    import os
    import uvicorn
    import webbrowser
    import threading
    import time
    
    repo_name = args.repo_name if args.repo_name else os.path.basename(os.getcwd())
    os.environ["VCS_REPO_NAME"] = repo_name
    
    print(f"Launching Nexus VCS Dashboard for repository: {repo_name}...")
    
    def open_browser():
        time.sleep(1.5)
        webbrowser.open("http://127.0.0.1:8000")
        
    threading.Thread(target=open_browser, daemon=True).start()
    
    from api.main import app
    uvicorn.run(app, host="127.0.0.1", port=8000)
