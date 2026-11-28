"""Publica um story (story.jpg) de uma pasta da fila. Uso: python publicar_story.py fila/AAAA-MM-DD/story-cargo-x [--teste]"""
import datetime, json, os, pathlib, sys
from publicar import chamar, conta_ig, aguardar, TZ

pasta = pathlib.Path(sys.argv[1])
marca = pasta / "publicado.json"
if marca.exists():
    print("Já publicado:", pasta)
    sys.exit(0)
url = os.environ.get("PAGES_URL", "").rstrip("/") + "/" + str(pasta).replace("\\", "/") + "/story.jpg"
print("Story:", url)
if "--teste" in sys.argv:
    print("MODO TESTE: nada foi publicado.")
    sys.exit(0)
uid = conta_ig()
c = chamar("POST", f"{uid}/media", media_type="STORIES", image_url=url)["id"]
aguardar(c)
pub = chamar("POST", f"{uid}/media_publish", creation_id=c)
marca.write_text(json.dumps({"id": pub.get("id"), "em": datetime.datetime.now(TZ).isoformat()}), encoding="utf-8")
print("Publicado:", pub)
