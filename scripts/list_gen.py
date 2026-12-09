#!/usr/bin/env python3
import sys
import xml.etree.ElementTree as ET
import csv
from urllib.request import urlretrieve
from pathlib import Path
import requests
import shutil
from urllib.parse import urlencode

TMDB_KEY = Path("scripts/tmdb_api_key").read_text().strip()

def populate_book(row):
    if row["cover_url"] is not None and row["cover_url"] != "" and row["url"] is not None and row["url"] != "":
        return False

    if row["isbn"] is not None:
        row["cover_url"] = f"https://covers.openlibrary.org/b/isbn/{row["isbn"]}-S.jpg"
        return True

def populate_feelie(row):
    if row["cover_url"] is not None and row["cover_url"] != "" and row["url"] is not None and row["url"] != "":
        return False

    print(f"fetching tmdb data for {row["title"]}")
    query = urlencode({ "query": row["title"] })
    tmdb_url = f"https://api.themoviedb.org/3/search/movie?{query}"
    response = requests.get(tmdb_url, headers={
            "Authorization": f"Bearer {TMDB_KEY}",
            "accept": "application/json",
        })

    if response.status_code != 200:
        if "Retry-After" in response.headers:
            raise requests.exceptions.RequestException(f"must retry after {response.headers["Retry-After"]}")
        else:
            raise requests.exceptions.RequestException(f"unknown API error")

    results = response.json()["results"]

    if len(results) == 0:
        return False

    tmdb_id = results[0]["id"]
    poster_path = results[0]["poster_path"]
    row["cover_url"] = f"https://image.tmdb.org/t/p/w92{poster_path}"
    row["url"] = f"https://themoviedb.org/movie/{tmdb_id}"
    return True

def get_cached_image(url):
    img_file = url.rsplit("/", 1)[-1]
    img_path = f"images/{img_file}"

    if not Path(img_path).exists():
        print(f"retrieving {img_path}")
        filename, headers = urlretrieve(url, img_path)
        shutil.copy(img_path, f"publish/{img_path}")

    img = ET.parse("templates/image.html").getroot()
    img.set("src", f"/{img_path}")
    return img

def main():
    if len(sys.argv) != 2:
        raise SystemExit(f"Usage: {sys.argv[0]} LIST_TYPE")

    list_type = sys.argv[1]
    list_path = f"{list_type}/list"
    output_path = f"publish/{list_type}/index.html"

    tree = ET.parse(output_path)
    root = tree.getroot()

    tbody = root.find(f".//table[@id='{list_type}']").find(f".//tbody")

    with open(list_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="|")
        fieldnames = reader.fieldnames
        rows = []
        rows_changed = False

        for row in reader:
            if list_type == "books":
                row_changed = populate_book(row)
                rows_changed = rows_changed or row_changed
            else:
                row_changed = populate_feelie(row)
                rows_changed = rows_changed or row_changed

            tr = ET.Element("tr")
            tbody.append(tr)
            td = ET.Element("td")
            tr.append(td)

            if row["cover_url"] is not None:
                a = ET.Element("a")
                td.append(a)
                a.set("name", row["title"])
                img = get_cached_image(row["cover_url"])
                a.append(img)

            # title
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

            td = ET.Element("td")
            tr.append(td)
            if row["url"] is not None and row["url"] != "":
                a = ET.Element("a")
                td.append(a)
                a.set("href", row["url"])
                a.text = "view"
            else:
                td.text = "unavailable"

            rows.append(row)

    tree.write(output_path, encoding="utf-8", xml_declaration=False,
               short_empty_elements=False)

    if rows_changed:
        with open(list_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, delimiter="|")
            writer.writeheader()
            writer.writerows(rows)

main()
