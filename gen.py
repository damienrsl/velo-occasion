"""Fabrique corps.html (tableau photos d'abord) à partir d'une liste d'annonces retenues.
usage : python3 gen.py <donnees.json> <dossier des annonces enregistrées> <corps.html>
Les photos sont affichées depuis Leboncoin (aucune copie dans le dépôt).
"""
import html
import json
import os
import re
import sys

DATA, ANNONCES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]

CSS = """
main{max-width:980px}
.hero h1{font-size:clamp(34px,8vw,56px);line-height:.98;margin:0 0 8px}
.hero p{margin:0;font-size:17px;color:var(--texte-2)}
.regle{margin:18px 0 0;padding:12px 14px;border:1px solid var(--bord);border-radius:14px;font-size:15px;line-height:1.45;color:var(--texte)}
.ligne{margin:30px 0 40px}
.tete{display:flex;align-items:flex-start;gap:12px;margin-bottom:10px}
.tete h2{font-size:clamp(20px,5.2vw,26px);line-height:1.1;margin:0 0 4px}
.rang{font:700 30px/1 var(--large);color:var(--accent);min-width:34px}
.infos{margin:0;font:500 13px/1.5 var(--police-mono);letter-spacing:.03em;color:var(--texte-2);text-transform:uppercase}
.note{display:inline-block;margin-top:6px;padding:3px 10px;border-radius:999px;background:var(--accent);color:#111;font:700 14px var(--police-mono);letter-spacing:.02em}
.drapeau{display:inline-block;margin:6px 0 0 6px;padding:2px 9px;border:1px solid var(--bord);border-radius:999px;color:var(--texte);font:500 13px var(--police-mono)}
.fiche{margin-left:auto;align-self:center;font:600 13px var(--police-mono);text-transform:uppercase;letter-spacing:.06em;color:var(--accent);text-decoration:none;border:1px solid var(--bord);border-radius:999px;padding:10px 14px;white-space:nowrap}
.photos{display:grid;gap:6px;grid-template-columns:2fr 1fr;grid-template-rows:1fr 1fr}
.photos a{display:block;overflow:hidden;border-radius:14px;background:#1d1f24}
.photos a:first-child{grid-row:1/span 2}
.photos img{width:100%;height:100%;object-fit:cover;display:block;aspect-ratio:4/3}
.photos.n1{grid-template-columns:1fr;grid-template-rows:1fr}
.photos.n2 a:nth-child(2){grid-row:1/span 2}
.avis{margin:12px 0 0;padding:0;list-style:none;font-size:16px;line-height:1.45}
.avis li{margin:0 0 7px;padding-left:92px;position:relative;color:var(--texte)}
.avis b{position:absolute;left:0;top:2px;font:600 12px var(--police-mono);letter-spacing:.06em;text-transform:uppercase;color:var(--texte-2)}
.avis li.contre{color:var(--texte-2)}
@media (min-width:700px){.photos{gap:8px}.ligne{margin:36px 0 48px}}
.pied{margin-top:40px;color:var(--texte-3);font-size:14px;line-height:1.5}
.aussi{margin:10px 0 0;font-size:15px;line-height:1.5;color:var(--texte-2)}
.aussi a{color:var(--accent)}
.voisin{margin:16px 0 0}
.voisin a{display:inline-block;font:600 13px var(--police-mono);text-transform:uppercase;letter-spacing:.06em;color:var(--accent);text-decoration:none;border:1px solid var(--bord);border-radius:999px;padding:10px 14px}
"""


def trouve(o):
    if isinstance(o, dict):
        if "list_id" in o and "body" in o:
            return o
        for v in o.values():
            r = trouve(v)
            if r:
                return r
    elif isinstance(o, list):
        for v in o:
            r = trouve(v)
            if r:
                return r
    return None


def photos(ident):
    p = os.path.join(ANNONCES, "%s.html" % ident)
    s = open(p, encoding="utf-8", errors="replace").read()
    m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', s, re.S)
    a = trouve(json.loads(m.group(1)))
    im = a.get("images") or {}
    grandes = im.get("urls_large") or im.get("urls") or []
    return grandes[:3]


def e(t):
    return html.escape(t, quote=True)


def insecables(o):
    """Espaces insécables : 1 200 €, 1,77 m, « mot », avant les deux-points."""
    if isinstance(o, dict):
        return {k: (v if k in ("id", "url", "photos") else insecables(v)) for k, v in o.items()}
    if isinstance(o, list):
        return [insecables(v) for v in o]
    if isinstance(o, str):
        if o.startswith(("http", "../")) or o.endswith("/"):
            return o
        o = re.sub(r"(\d) (\d{3})(?!\d)", "\\1\u202f\\2", o)
        o = re.sub(r"(\d) (€|kg|km|mm|m\b|vitesses)", "\\1\u00a0\\2", o)
        o = o.replace("« ", "«\u00a0").replace(" »", "\u00a0»")
        o = re.sub(r" ([:;?!])", "\u00a0\\1", o)
        return o
    return o


def main():
    d = insecables(json.load(open(DATA, encoding="utf-8")))
    out = ['<!doctype html>\n<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">',
           '<meta name="robots" content="noindex">',
           "<title>%s</title>\n<style>\n/*KIT*/%s</style></head>\n<body>\n<main>" % (e(d["titre"]), CSS),
           '<header class="hero"><div><p class="etiquette">%s</p><h1>%s</h1><p>%s</p><p class="regle">%s</p>%s</div></header>' % (
               e(d["etiquette"]), e(d["titre"]), e(d["chapo"]), e(d["regle"]),
               ('<p class="voisin"><a href="%s">%s</a></p>' % (e(d["voisin"][1]), e(d["voisin"][0]))) if d.get("voisin") else "")]
    for n, v in enumerate(d["velos"], 1):
        url = v.get("url") or "https://www.leboncoin.fr/ad/velos/%s" % v["id"]
        ph = v.get("photos") or photos(v["id"])
        drap = "".join('<span class="drapeau">%s</span>' % e(x) for x in v.get("drapeaux", []))
        imgs = "".join(
            '<a href="%s" target="_blank" rel="noopener"><img src="%s" alt="%s" loading="lazy" referrerpolicy="no-referrer" onerror="this.parentNode.style.display=\'none\'"></a>' % (
                e(url), e(u), e(v["nom"])) for u in ph)
        avis = "".join('<li class="%s"><b>%s</b>%s</li>' % (c, e(k), e(t)) for c, k, t in (
            ("pour", "Pour", v.get("pour", "")), ("contre", "Contre", v.get("contre", "")), ("ask", "À demander", v.get("demander", ""))) if t)
        aussi = ""
        if v.get("aussi"):
            aussi = '<p class="aussi">Aussi en vente : ' + " · ".join(
                '<a href="%s" target="_blank" rel="noopener">%s</a>' % (e(u), e(l)) for l, u in v["aussi"]) + "</p>"
        out.append(
            '<section class="ligne"><div class="tete"><span class="rang">%d</span><div><h2>%s</h2><p class="infos">%s</p><span class="note">%s / 10</span>%s</div>'
            '<a class="fiche" href="%s" target="_blank" rel="noopener">annonce</a></div><div class="photos n%d">%s</div><ul class="avis">%s</ul>%s</section>' % (
                n, e(v["nom"]), e(v["infos"]), e(v["note"]), drap, e(url), len(ph), imgs, avis, aussi))
    out.append('<p class="pied">%s</p>\n</main>\n</body></html>' % e(d["pied"]))
    open(OUT, "w", encoding="utf-8").write("\n".join(out))
    print("écrit", OUT, "·", len(d["velos"]), "vélos")


main()
