"""Publica la wiki en stivenft202/The-last-wave-wiki (rama main) y activa Pages.

Uso: python3 publicar_github.py
Sube index.html, iconos/, fuentes, data/ y generar_wiki.py (sin capturas).
Sin credenciales en el archivo: usa el conector custom.github-wiki.
"""
import sys, os, json, base64, hashlib, urllib.request, urllib.error
sys.path.insert(0, os.path.expanduser('~/workspace/custom-connectors/custom.github-wiki/bin'))
from github_common import API_BASE, OWNER, REPO, build_request

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a):
        raise RuntimeError('redirect')

def call(method, url, data=None):
    req = build_request(url, method=method,
                        data=json.dumps(data).encode() if data is not None else None,
                        content_type='application/json' if data is not None else None)
    try:
        with urllib.request.build_opener(NoRedirect()).open(req, timeout=120) as r:
            return r.status, json.loads(r.read().decode() or '{}')
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode() or '{}')

base = f'{API_BASE}/repos/{OWNER}/{REPO}'
LOCAL = os.path.dirname(os.path.abspath(__file__))
SKIP_DIRS = {'capturas', '__pycache__'}

# estado actual de main (puede no existir si el repo está vacío)
st, ref = call('GET', f'{base}/git/ref/heads/main')
parent_sha = ref['object']['sha'] if st == 200 else None
remote = {}
base_tree = None
if parent_sha:
    _, commit = call('GET', f'{base}/git/commits/{parent_sha}')
    base_tree = commit['tree']['sha']
    _, tree = call('GET', f'{base}/git/trees/{base_tree}?recursive=1')
    remote = {t['path']: t['sha'] for t in tree['tree'] if t['type'] == 'blob'}
print('main actual:', parent_sha, 'archivos remotos:', len(remote))

def gitsha(data):
    return hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()

entries, changed = [], []
for root, dirs, files in os.walk(LOCAL):
    dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
    for fn in sorted(files):
        lp = os.path.join(root, fn)
        rp = os.path.relpath(lp, LOCAL)
        data = open(lp, 'rb').read()
        if remote.get(rp) == gitsha(data):
            continue
        st, blob = call('POST', f'{base}/git/blobs',
                        {'content': base64.b64encode(data).decode(), 'encoding': 'base64'})
        if st not in (200, 201):
            print('ERROR blob', rp, st, blob); sys.exit(1)
        entries.append({'path': rp, 'mode': '100644', 'type': 'blob', 'sha': blob['sha']})
        changed.append(rp)
print('cambios:', len(changed))

if entries:
    payload = {'tree': entries}
    if base_tree:
        payload['base_tree'] = base_tree
    st, newtree = call('POST', f'{base}/git/trees', payload)
    if st not in (200, 201):
        print('ERROR tree', st, newtree); sys.exit(1)
    msg = 'Wiki: animales nuevos con imagen y datos, creador dos pestanas, antidoto, cajas de madera, inventario DIOS, antorchas en pared frontal, caida por explosion y caneca contenedor (2026-12-20)'
    st, newcom = call('POST', f'{base}/git/commits',
                      {'message': msg, 'tree': newtree['sha'],
                       'parents': [parent_sha] if parent_sha else []})
    if st not in (200, 201):
        print('ERROR commit', st, newcom); sys.exit(1)
    if parent_sha:
        st, r = call('PATCH', f'{base}/git/refs/heads/main', {'sha': newcom['sha']})
    else:
        st, r = call('POST', f'{base}/git/refs', {'ref': 'refs/heads/main', 'sha': newcom['sha']})
    print('ref main:', st, 'commit:', newcom['sha'])
    if st not in (200, 201):
        print('ERROR ref', r); sys.exit(1)

# GitHub Pages desde main /
st, pages = call('GET', f'{base}/pages')
print('pages GET:', st, pages.get('html_url') if st == 200 else pages)
if st == 404:
    st, pages = call('POST', f'{base}/pages', {'source': {'branch': 'main', 'path': '/'}})
    print('pages POST:', st, json.dumps(pages)[:500])
