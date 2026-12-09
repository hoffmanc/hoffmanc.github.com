#!/usr/bin/env python3
import sys
import re
import xml.etree.ElementTree as ET

def main():
    if len(sys.argv) != 2:
        raise SystemExit(f"Usage: {sys.argv[0]} <html file>")

    html_path = sys.argv[1]
    html_tree = ET.parse(html_path)
    html_root = html_tree.getroot()
    html_title = html_root.find(".//title").text
    link_tags = html_root.findall(".//main//a[@href != '']")

    links_path = "publish/links/index.html"
    links_tree = ET.parse(links_path)
    links_root = links_tree.getroot()
    tbody = links_root.find(".//tbody")
    for t in link_tags:
        if not t.get("href").startswith("http"):
            continue

        tr = ET.Element("tr")
        tbody.append(tr)

        td = ET.Element("td")
        tr.append(td)
        a = ET.Element("a")
        td.append(a)
        a.text = t.text
        a.set("href", t.get("href"))

        td = ET.Element("td")
        tr.append(td)
        a = ET.Element("a")
        td.append(a)
        a.text = html_title
        a.set("href", re.sub("^publish", "", html_path))

    links_tree.write(links_path, encoding="utf-8", xml_declaration=False,
               short_empty_elements=False)

main()
