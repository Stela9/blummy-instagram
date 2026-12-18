#!/usr/bin/env python3
"""Publica un carrusel de posts.json en el Instagram de Blummy (@blummy.es).

Uso: python3 publicar.py <post>            (publica)
     python3 publicar.py <post> --prueba   (crea los contenedores pero NO publica)

El token no está aquí: lo añade el proxy de la sesión a las llamadas a graph.facebook.com.
Las imágenes se leen de este repositorio público (raw.githubusercontent.com).
"""
import json, os, subprocess, sys, time, urllib.parse

IG = "17841449949787792"  # @blummy.es
API = "https://graph.facebook.com/v21.0"
# Dirección fija de la versión actual (evita que la caché de GitHub sirva imágenes antiguas)
_SHA = subprocess.run(["git", "-C", os.path.dirname(os.path.abspath(__file__)), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip() or "main"
RAW = f"https://raw.githubusercontent.com/Stela9/blummy-instagram/{_SHA}"


def call(method, path, **data):
    cmd = ["curl", "-s", "-X", method, f"{API}/{path}"]
    for k, v in data.items():
        cmd += ["--data-urlencode", f"{k}={v}"]
    out = subprocess.run(cmd, capture_output=True, text=True).stdout
    res = json.loads(out or "{}")
    if "error" in res:
        sys.exit(f"ERROR en {path}: {res['error'].get('message')}")
    return res


def get(path, fields):
    return call("GET", f"{path}?fields={urllib.parse.quote(fields)}")


def wait(cid):
    for _ in range(30):
        st = get(cid, "status_code")["status_code"]
        if st == "FINISHED":
            return
        if st in ("ERROR", "EXPIRED"):
            sys.exit(f"ERROR: contenedor {cid} en estado {st}")
        time.sleep(4)
    sys.exit(f"ERROR: el contenedor {cid} no terminó a tiempo")


def main():
    name, test = sys.argv[1], "--prueba" in sys.argv
    post = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "posts.json")))[name]
    first_line = post["caption"].splitlines()[0]
    # No publicar dos veces el mismo post
    for m in get(f"{IG}/media", "caption,permalink").get("data", []):
        if (m.get("caption") or "").startswith(first_line):
            print(f"YA PUBLICADO: {m.get('permalink')}")
            return
    if post["n"] == 1:  # post de una sola imagen (no carrusel)
        cid = call("POST", f"{IG}/media", image_url=f"{RAW}/{name}/01.jpg", caption=post["caption"])["id"]
        wait(cid)
        if test:
            print(f"PRUEBA OK: imagen {cid} lista y SIN publicar")
            return
        mid = call("POST", f"{IG}/media_publish", creation_id=cid)["id"]
        print(f"PUBLICADO: {get(mid, 'permalink')['permalink']}")
        return
    children = []
    for i in range(1, post["n"] + 1):
        url = f"{RAW}/{name}/{i:02d}.jpg"
        cid = call("POST", f"{IG}/media", image_url=url, is_carousel_item="true")["id"]
        wait(cid)
        children.append(cid)
    car = call("POST", f"{IG}/media", media_type="CAROUSEL", children=",".join(children), caption=post["caption"])["id"]
    wait(car)
    if test:
        print(f"PRUEBA OK: carrusel {car} con {len(children)} imágenes, listo y SIN publicar")
        return
    mid = call("POST", f"{IG}/media_publish", creation_id=car)["id"]
    print(f"PUBLICADO: {get(mid, 'permalink')['permalink']}")


if __name__ == "__main__":
    main()
