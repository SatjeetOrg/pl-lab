#!/usr/bin/env python3
"""Create the seeded review branches for the pl-lab repo.

Run from the repo root, on a clean checkout of main:
    python3 make_branches.py            # create local branches only
    python3 make_branches.py --push     # also push them to origin

Each branch starts from main and makes ONE change. Nothing is applied to AWS.
"""
import subprocess
import sys

BASE = "main"


def run(*args):
    subprocess.run(args, check=True)


def edit(path, old, new, count=1):
    text = open(path).read()
    if text.count(old) != count:
        sys.exit(f"{path}: expected {count} match(es) of {old!r}, found {text.count(old)}")
    open(path, "w").write(text.replace(old, new))


def remove_block(path, start_marker):
    """Delete a top-level HCL block that begins with start_marker."""
    lines = open(path).read().split("\n")
    out, skipping, found = [], False, False
    for line in lines:
        if not skipping and line.startswith(start_marker):
            skipping, found = True, True
            continue
        if skipping:
            if line == "}":
                skipping = False
            continue
        out.append(line)
    if not found:
        sys.exit(f"{path}: block {start_marker!r} not found")
    text = "\n".join(out).rstrip("\n") + "\n"
    open(path, "w").write(text)


def drop_condition(path):
    text = open(path).read()
    block = (
        "      Condition = {\n"
        '        ArnEquals = { "aws:SourceArn" = aws_sns_topic.events.arn }\n'
        "      }\n"
    )
    if text.count(block) != 1:
        sys.exit("SNS condition block not found exactly once")
    open(path, "w").write(text.replace(block, ""))


def b1():  # lambda timeout above queue visibility timeout
    edit("variables.tf", "  default     = 30\n", "  default     = 90\n")


def b2():  # worker loses permission to delete messages
    edit("main.tf", '      "sqs:DeleteMessage",\n', "")


def b3():  # SNS publish allowed from any topic
    drop_condition("main.tf")


def b4():  # API loses its path to the database
    remove_block("main.tf", 'resource "aws_vpc_security_group_ingress_rule" "db_from_api"')


def b5():  # messages go to the DLQ after a single failure
    edit("variables.tf", "  default     = 3\n", "  default     = 1\n")


def b6():  # harmless capacity change
    edit("main.tf", "  memory_size      = 128\n", "  memory_size      = 256\n")


def b7():  # comments only
    edit(
        "main.tf",
        "data \"aws_vpc\" \"default\" {",
        "# The default VPC is looked up, not created. Security groups attach to it.\n"
        "data \"aws_vpc\" \"default\" {",
    )


BRANCHES = [
    ("risk/lambda-timeout-90", b1, "Raise Lambda timeout to 90s"),
    ("risk/remove-delete-message", b2, "Drop sqs:DeleteMessage from worker policy"),
    ("risk/open-sns-policy", b3, "Simplify SQS policy for SNS"),
    ("risk/remove-db-ingress", b4, "Remove unused database ingress rule"),
    ("risk/max-receive-1", b5, "Send failed messages to DLQ after one try"),
    ("clean/memory-256", b6, "Raise Lambda memory to 256 MB"),
    ("clean/comment-only", b7, "Add explanatory comment"),
]


def main():
    push = "--push" in sys.argv
    for name, change, message in BRANCHES:
        run("git", "checkout", "-q", BASE)
        run("git", "checkout", "-q", "-b", name)
        change()
        run("git", "add", "-A")
        run("git", "commit", "-q", "-m", message)
        if push:
            run("git", "push", "-q", "-u", "origin", name)
        print(f"created {name}")
    run("git", "checkout", "-q", BASE)


if __name__ == "__main__":
    main()
