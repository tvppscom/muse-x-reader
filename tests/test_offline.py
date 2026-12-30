#!/usr/bin/env python3
"""Offline self-check: no network, no account, no paid service."""
import importlib.util, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def load(name, rel):
    spec=importlib.util.spec_from_file_location(name, ROOT/rel)
    mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
def skill_text(): return (ROOT/"SKILL.md").read_text(encoding="utf-8")
def check_frontmatter():
    text=skill_text(); assert text.startswith("---\n"), "missing frontmatter"
    assert f"name: {ROOT.name}" in text.split("---",2)[1], "name mismatch"
    assert "description:" in text.split("---",2)[1], "missing description"

import tempfile
def main():
    check_frontmatter(); m=load("xread","scripts/xread.py")
    assert m.status_id("https://x.com/a/status/123456789")=="123456789"
    assert m.classify_http(404)=="not_found" and m.classify_http(429)=="rate_limited"
    s=m.slim({"id":"1","url":"https://x.com/a/status/1","author":{"name":"A","screen_name":"a"},"text":"hi","in_reply_to_screen_name":"b","in_reply_to_status_id":"2"})
    assert s["reply_to"]=={"status_id":"2","handle":"b"} and s["source_url"]
    with tempfile.TemporaryDirectory() as td:
        out=Path(td)/"post.md"; assert m.emit("hello",str(out))==0
        assert m.emit("replace",str(out))==2 and out.read_text().strip()=="hello"
    print("x-reader offline ok")
if __name__=="__main__": main()
