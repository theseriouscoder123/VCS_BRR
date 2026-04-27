#!/usr/bin/env python3
import argparse
import sys
import os
from cli import commands

def main():
    parser = argparse.ArgumentParser(description="Mini Version Control System")
    parser.add_argument("--debug", action="store_true", help="Enable debug mode tracing")
    
    subparsers = parser.add_subparsers(dest="command", required=True)
    
    # init
    parser_init = subparsers.add_parser("init", help="Initialize a new repository")
    parser_init.set_defaults(func=commands.init)
    
    # add
    parser_add = subparsers.add_parser("add", help="Add file contents to the staging index")
    parser_add.add_argument("files", nargs="+", help="Files to add")
    parser_add.set_defaults(func=commands.add)
    
    # commit
    parser_commit = subparsers.add_parser("commit", help="Record changes to the repository")
    parser_commit.add_argument("-m", "--message", required=True, help="Commit message")
    parser_commit.set_defaults(func=commands.commit)
    
    # status
    parser_status = subparsers.add_parser("status", help="Show the working tree status")
    parser_status.set_defaults(func=commands.status)
    
    # log
    parser_log = subparsers.add_parser("log", help="Show commit history")
    parser_log.set_defaults(func=commands.log)
    
    # checkout
    parser_checkout = subparsers.add_parser("checkout", help="Restore files from a commit")
    parser_checkout.add_argument("commit_hash", help="Hash of the commit to checkout")
    parser_checkout.set_defaults(func=commands.checkout)
    
    # diff
    parser_diff = subparsers.add_parser("diff", help="Show changes between working tree and HEAD")
    parser_diff.add_argument("file", help="File to compare")
    parser_diff.set_defaults(func=commands.diff)
    
    # ui
    parser_ui = subparsers.add_parser("ui", help="Launch the Visual Dashboard")
    parser_ui.add_argument("repo_name", nargs="?", default="", help="Optional name of the repository to display")
    parser_ui.set_defaults(func=commands.ui)
    
    args = parser.parse_args()
    
    if args.debug:
        os.environ['VCS_DEBUG'] = '1'

    # Execute
    args.func(args)

if __name__ == "__main__":
    main()
