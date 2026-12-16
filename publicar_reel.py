#!/usr/bin/env python3
"""Publica un reel de reels.json en el Instagram de Blummy (también sale en el perfil).

Uso: python3 publicar_reel.py <reel>            (publica)
     python3 publicar_reel.py <reel> --prueba   (prepara el vídeo en Instagram SIN publicarlo)
"""
import json, os, sys, time
from publicar import IG, RAW, call, get

DIR = os.path.dirname(os.path.abspath(__file__))


def main():
    name, test = sys.argv[1], "--prueba" in sys.argv
    reel = json.load(open(os.path.join(DIR, "reels.json")))[name]
    first = reel["caption"].splitlines()[0]
    for m in get(f"{IG}/media", "caption,permalink").get("data", []):
        if (m.get("caption") or "").startswith(first):
            print(f"YA PUBLICADO: {m.get('permalink')}")
            return
    cid = call("POST", f"{IG}/media", media_type="REELS", video_url=f"{RAW}/{reel['video']}",
               cover_url=f"{RAW}/{reel['cover']}", caption=reel["caption"], share_to_feed="true")["id"]
    for _ in range(60):  # el vídeo tarda más en procesarse
        st = get(cid, "status_code,status")
        if st["status_code"] == "FINISHED":
            break
        if st["status_code"] in ("ERROR", "EXPIRED"):
            sys.exit(f"ERROR: {st.get('status')}")
        time.sleep(10)
    else:
        sys.exit("ERROR: el vídeo no terminó de procesarse")
    if test:
        print(f"PRUEBA OK: reel {cid} listo y SIN publicar")
        return
    mid = call("POST", f"{IG}/media_publish", creation_id=cid)["id"]
    print(f"PUBLICADO: {get(mid, 'permalink')['permalink']}")


if __name__ == "__main__":
    main()
