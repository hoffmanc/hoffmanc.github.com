from urllib.request import urlretrieve
import subprocess
from pathlib import Path
import xml.etree.ElementTree as ET

def set_pubdate(file, root):
    pubdate = subprocess.check_output(
        ["git", "log", "-1", "--format=%cd", "--date=iso", "--", file],
        text=True
    ).strip()
    time = root.find(".//time[@id='pubdate']")
    time.text = pubdate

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
