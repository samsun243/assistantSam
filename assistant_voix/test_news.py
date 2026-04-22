import urllib.request
import xml.etree.ElementTree as ET
url = "https://news.google.com/rss?hl=fr&gl=FR&ceid=FR:fr"
try:
    with urllib.request.urlopen(url, timeout=8) as r:
        tree = ET.parse(r)
    items = tree.findall('.//item/title')
    for i in items[:5]:
        print(i.text)
except Exception as e:
    print("Error:", e)
