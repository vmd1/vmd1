"""Keep only the isometric graphic from the lowlighter/metrics calendar card: no title, no stats."""
import re
import sys

card = open(sys.argv[1], encoding="utf-8").read()
graphic = re.search(r'<svg version="1\.1"[^>]*>(.*?)</svg>', card, re.S)
if not graphic:
    sys.exit("no calendar graphic found; the card's layout has changed")
colours = "".join(re.findall(r":root\s*\{[^}]*\}", card))
with open(sys.argv[2], "w", encoding="utf-8") as out:
    out.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -6 424 274" width="424" height="274">'
              f"<style>{colours}</style>{graphic.group(1)}</svg>\n")
