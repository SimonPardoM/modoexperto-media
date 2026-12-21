#!/usr/bin/env python3
"""Sube, borra, lista y descarga archivos del repo SimonPardoM/modoexperto-media desde el Mac,
con el token de _meta/token-github.txt (nunca se imprime). Cada orden = 1 commit.
Uso (desde la carpeta de trabajo):
  python3 _meta/github.py listar   <ruta_repo>
  python3 _meta/github.py subir    <ruta_repo_destino> <archivo_local> [...]   (se suben con su nombre dentro del destino)
  python3 _meta/github.py borrar   <ruta_repo> [...]                           (archivos o carpetas enteras)
  python3 _meta/github.py descargar <ruta_repo_carpeta> <carpeta_local>
NUNCA subas token, credenciales, youtube.txt ni nada de _meta/: el repo es público."""
import sys, os, json, base64, urllib.request, urllib.error
REPO = "SimonPardoM/modoexperto-media"; API = f"https://api.github.com/repos/{REPO}"
def token():
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "token-github.txt")
    for l in open(p):
        if l.startswith("GITHUB_TOKEN="): return l.split("=", 1)[1].strip()
    sys.exit("ERROR: falta GITHUB_TOKEN en _meta/token-github.txt")
H = {"Authorization": "Bearer " + token(), "Accept": "application/vnd.github+json", "User-Agent": "modoexperto-mac"}
def api(m, path, d=None, raw=False):
    r = urllib.request.Request(API + path if path.startswith("/") else path, method=m, headers=H, data=json.dumps(d).encode() if d is not None else None)
    try:
        with urllib.request.urlopen(r, timeout=120) as x: b = x.read(); return b if raw else json.loads(b or b"{}")
    except urllib.error.HTTPError as e:
        if e.code == 401: sys.exit("ERROR_TOKEN: el token de GitHub no vale o ha caducado (renovarlo en github.com y guardarlo en _meta/token-github.txt)")
        sys.exit(f"ERROR HTTP {e.code} en {m} {path}: {e.read()[:200].decode(errors='ignore')}")
def tree():
    ref = api("GET", "/git/ref/heads/main")["object"]["sha"]; c = api("GET", f"/git/commits/{ref}")
    t = api("GET", f"/git/trees/{c['tree']['sha']}?recursive=1"); return ref, c["tree"]["sha"], [e for e in t["tree"] if e["type"] == "blob"]
def commit(entries, msg):
    ref, base, _ = tree()
    nt = api("POST", "/git/trees", {"base_tree": base, "tree": entries})["sha"]
    nc = api("POST", "/git/commits", {"message": msg + "\n\nCo-Authored-By: Claude <noreply@anthropic.com>", "tree": nt, "parents": [ref]})["sha"]
    api("PATCH", "/git/refs/heads/main", {"sha": nc}); print("COMMIT", nc[:7])
cmd, args = sys.argv[1], sys.argv[2:]
if cmd == "listar":
    pre = args[0].strip("/") + "/"; fs = [e["path"] for e in tree()[2] if e["path"].startswith(pre)]
    print("\n".join(fs) if fs else "VACIO")
elif cmd == "subir":
    dest = args[0].strip("/"); ents = []
    for f in args[1:]:
        if "_meta" in os.path.abspath(f).split(os.sep) or os.path.basename(f).startswith(("token", "youtube")): sys.exit(f"ERROR: no se sube {f} (privado)")
        b = api("POST", "/git/blobs", {"content": base64.b64encode(open(f, "rb").read()).decode(), "encoding": "base64"})["sha"]
        ents.append({"path": f"{dest}/{os.path.basename(f)}", "mode": "100644", "type": "blob", "sha": b})
    commit(ents, f"Mac: sube {dest} ({len(ents)} archivos)"); print("SUBIDO", len(ents))
elif cmd == "borrar":
    fs = tree()[2]; ents = []
    for a in args:
        a = a.strip("/"); ents += [{"path": e["path"], "mode": "100644", "type": "blob", "sha": None} for e in fs if e["path"] == a or e["path"].startswith(a + "/")]
    if not ents: print("NADA_QUE_BORRAR"); sys.exit(0)
    commit(ents, "Mac: limpieza " + ", ".join(args)); print("BORRADO", len(ents))
elif cmd == "descargar":
    pre = args[0].strip("/") + "/"; os.makedirs(args[1], exist_ok=True); n = 0
    for e in tree()[2]:
        if e["path"].startswith(pre):
            p = os.path.join(args[1], e["path"][len(pre):]); os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, "wb").write(base64.b64decode(api("GET", f"/git/blobs/{e['sha']}")["content"])); n += 1
    print("DESCARGADO", n)
else: sys.exit(__doc__)
