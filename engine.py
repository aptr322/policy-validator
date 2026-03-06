#!/usr/bin/env python3
"""Compliance engine: reads SMT-LIB template + JSON request, runs Z3 in-process."""

import json
import re
import sys
from z3 import Solver, sat

def parse_template(path):
    """Split template into declarations and named rules."""
    decls = []
    rules = []  # list of (name, assertion_line)
    with open(path) as f:
        for line in f:
            stripped = line.strip()
            if stripped.startswith("(declare-const"):
                decls.append(stripped)
            elif stripped.startswith("(assert"):
                m = re.search(r':named\s+([^)]+)\)', stripped)
                name = m.group(1) if m else stripped
                rules.append((name, stripped))
    return decls, rules

def request_assertions(data):
    """Convert JSON dict to SMT-LIB assertions."""
    out = []
    for k, v in data.items():
        if isinstance(v, bool):
            out.append(f"(assert (= {k} {'true' if v else 'false'}))")
        elif isinstance(v, float):
            out.append(f"(assert (= {k} {v}))")
        elif isinstance(v, int):
            out.append(f"(assert (= {k} {v}))")
        elif isinstance(v, str):
            out.append(f'(assert (= {k} "{v}"))')
    return out

def check(template_path, request_path):
    decls, rules = parse_template(template_path)
    with open(request_path) as f:
        req = json.load(f)
    req_lines = request_assertions(req)
    preamble = "\n".join(decls)
    req_block = "\n".join(req_lines)

    # Overall check
    s = Solver()
    all_rules = "\n".join(line for _, line in rules)
    s.from_string(f"{preamble}\n{all_rules}\n{req_block}")
    if s.check() == sat:
        print("COMPLIANT — all rules satisfied")
        return

    # Per-rule violation check
    print("NON-COMPLIANT — violated rules:")
    for name, line in rules:
        s = Solver()
        s.from_string(f"{preamble}\n{line}\n{req_block}")
        if s.check() != sat:
            print(f"  {name}")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(f"Usage: {sys.argv[0]} <template.smt2> <request.json>")
        sys.exit(1)
    check(sys.argv[1], sys.argv[2])
