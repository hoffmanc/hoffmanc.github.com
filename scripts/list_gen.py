#!/usr/bin/env python3
import sys
import xml.etree.ElementTree as ET
import csv
from pathlib import Path
from urllib.request import urlretrieve
import shutil
import subprocess

if len(sys.argv) != 2:
    raise SystemExit(f"Usage: {sys.argv[0]} LIST_TYPE")

list_type = sys.argv[1]
list_path = f"{list_type}/list"
output_path = f"publish/{list_type}/index.html"

tree = ET.parse(output_path)
root = tree.getroot()

pubdate = subprocess.check_output(
    ["git", "log", "-1", "--format=%cd", "--date=iso", "--", list_path],
    text=True
).strip()
time = root.find(".//time[@id='pubdate']")
time.text = pubdate

tbody = root.find(f".//table[@id='{list_type}']").find(f".//tbody")

with open(list_path, newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f, delimiter="|"):
        tr = ET.Element("tr")
        tbody.append(tr)

        if "cover_url" in row:
            td = ET.Element("td")
            tr.append(td)
            a = ET.Element("a")
            td.append(a)
            a.set("name", row["name"])

            img_file = row["cover_url"].rsplit("/", 1)[-1]
            img_path = f"images/{img_file}"

            if not Path(img_path).exists():
                print(f"retrieving {img_path}")
                filename, headers = urlretrieve(row["cover_url"], img_path)
                shutil.copy(img_path, f"publish/{img_path}")

            img = ET.parse("templates/image.html").getroot()
            img.set("src", f"/{img_path}")
            a.append(img)

        td = ET.Element("td")
        tr.append(td)
        u = ET.Element("u")
        td.append(u)
        u.text = row["title"]

        if "scene_quote" in row:
            td = ET.Element("td")
            tr.append(td)
            i = ET.Element("i")
            td.append(i)
            i.text = f"({row["scene_time"]})"
            div = ET.Element("div")
            td.append(div)
            div.text = row["scene_quote"]

        if "author_last" in row:
            td = ET.Element("td")
            tr.append(td)
            td.text = f"{row["author_first"]} {row["author_last"]}"

        if "url" in row:
            td = ET.Element("td")
            tr.append(td)
            if row["url"] != "":
                a = ET.Element("a")
                td.append(a)
                a.set("href", row["url"])
                a.text = "view"
            else:
                td.text = "unavailable"

tree.write(output_path, encoding="utf-8", xml_declaration=False,
           short_empty_elements=False)
