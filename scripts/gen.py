#!/usr/bin/env python3
import sys
import xml.etree.ElementTree as ET
import re
import subprocess

def set_pubdate(file, root):
    pubdate = subprocess.check_output(
        ["git", "log", "-1", "--format=%cd", "--date=iso", "--", file],
        text=True
    ).strip()
    time = root.find(".//time[@id='pubdate']")
    time.text = pubdate

def main():
    if len(sys.argv) != 2:
        raise SystemExit(f"Usage: {sys.argv[0]} CONTENT_FILE")
    output_path = sys.argv[1]
    content_path = re.sub("^publish/","", output_path)
    root = ET.parse(content_path).getroot()

    wrapper_path = "templates/index.html"
    wrapper_tree = ET.parse(wrapper_path)
    wrapper_root = wrapper_tree.getroot()

    set_pubdate(content_path, wrapper_root)
    body = wrapper_root.find(".//body")
    main_idx = list(body).index(wrapper_root.find(".//main"))
    body[main_idx] = root

    h1 = body.find(".//h1")
    title = wrapper_root.find(".//title")
    title.text = h1.text

    wrapper_tree.write(output_path, encoding="utf-8", xml_declaration=False,
               short_empty_elements=False)

main()
