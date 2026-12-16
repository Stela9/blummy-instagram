#!/usr/bin/env python3
"""Publica las historias de los destacados en el Instagram de Blummy, en orden.

Uso: python3 publicar_historias.py [carpeta]  (publica las que falten; por defecto, historias/)
     python3 publicar_historias.py --prueba   (crea la primera historia SIN publicarla)

Las historias no tienen texto con el que reconocerlas, así que el avance se guarda en
historias-hechas.txt. Si Meta corta por el límite de llamadas, se mira cuántas historias
hay publicadas antes de reintentar, para no repetir ninguna.
"""
import os, sys, time
from publicar import IG, RAW, call, get, wait

DIR = os.path.dirname(os.path.abspath(__file__))
HECHAS = os.path.join(DIR, "historias-hechas.txt")


def stories_count():
    return len(get(f"{IG}/stories", "id").get("data", []))


def main():
    test = "--prueba" in sys.argv
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    base = args[0] if args else "historias"  # carpeta: historias (destacados), historias-22...
    files = []
    for root, _, names in sorted(os.walk(os.path.join(DIR, base))):
        for f in sorted(names):
            if f.endswith(".jpg"):
                files.append(os.path.relpath(os.path.join(root, f), DIR))
    files.sort()
    done = set(open(HECHAS).read().split()) if os.path.exists(HECHAS) else set()
    for f in files:
        if f in done:
            continue
        cid = call("POST", f"{IG}/media", image_url=f"{RAW}/{f}", media_type="STORIES")["id"]
        wait(cid)
        if test:
            print(f"PRUEBA OK: historia {f} creada y SIN publicar")
            return
        before = stories_count()
        for intento in range(8):
            try:
                call("POST", f"{IG}/media_publish", creation_id=cid)
                break
            except SystemExit as e:
                print(f"  aviso: {e}; espero 5 minutos")
                time.sleep(300)
                if stories_count() > before:
                    break
        else:
            sys.exit(f"ERROR: no se pudo publicar {f}")
        with open(HECHAS, "a") as h:
            h.write(f + "\n")
        print(f"PUBLICADA: {f}")
        time.sleep(60)
    print("TODAS LAS HISTORIAS PUBLICADAS")


if __name__ == "__main__":
    main()
