#!/usr/bin/env python3
import sys
import xml.etree.ElementTree as ET
import csv
from pathlib import Path
from urllib.request import urlretrieve


if len(sys.argv) != 2:
    raise SystemExit(f"Usage: {sys.argv[0]} LIST_TYPE")

list_type = sys.argv[1]
list_path = f"{list_type}/list"
output_path = f"publish/{list_type}/index.html"

tree = ET.parse(output_path)
root = tree.getroot()
ul = root.find(f".//ul[@id='{list_type}']")

with open(list_path, newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f, delimiter="|"):
        li = ET.Element("li")
        ul.append(li)
        a = ET.Element("a")
        li.append(a)
        a.set("name", row["name"])

        img_file = f"images/{row["isbn"]}-S.jpg"
        url = f"https://covers.openlibrary.org/b/isbn/{row["isbn"]}-S.jpg"
        if not Path(img_file).exists:
            filename, headers = urlretrieve(url, img_file)
        img = ET.parse("templates/image.html").getroot()
        img.set("src", url)
        a.append(img)

        u = ET.Element("u")
        u.text = row["title"]
        a.append(u)

        span = ET.Element("span")
        span.text = f"by {row["author_first"]} {row["author_last"]}"
        a.append(span)

tree.write(output_path, encoding="utf-8", xml_declaration=False,
           short_empty_elements=False)
