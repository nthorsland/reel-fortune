#!/usr/bin/env python3
"""Builds the itch.io HTML5 zip from preview.html.
Usage: python3 tools/itch/build_itch.py [out_dir]
- dev mode off (the ?dev DEV button can't be opened)
- three.js r128, GLTFLoader and the fonts are bundled, so nothing loads from a CDN except PeerJS for co-op
- title and the version label say Reel Fortune instead of Remaster preview
- own save slot (itch.io runs on its own domain anyway)
Writes <out>/reel-fortune-itch/ (the folder) and <out>/reel-fortune-itch-<build>.zip
"""
import os, re, sys, shutil, subprocess, tempfile, zipfile
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
out = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(R, 'dist'))
s = open(os.path.join(R, 'preview.html'), encoding='utf-8').read()

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count: sys.exit(f'patch failed ({n} matches): {old[:70]!r}')
    s = s.replace(old, new)

build = re.search(r"const BUILD='([^']+)'", s).group(1)
rep('<title>Reel Fortune 3D (Preview)</title>', '<title>Reel Fortune</title>')
rep('<link rel="preconnect" href="https://fonts.googleapis.com">\n', '')
rep('<link href="https://fonts.googleapis.com/css2?family=Pixelify+Sans:wght@400;500;600;700&family=Nunito:wght@600;700;800;900&display=swap" rel="stylesheet">',
    '<link href="fonts/fonts.css" rel="stylesheet">')
rep('https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js', 'lib/three.min.js')
rep('https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/loaders/GLTFLoader.js', 'lib/GLTFLoader.js')
rep("const DEV=/[?&]dev\\b/.test(location.search),KEY='reel-fortune-3d-v1-preview'+(DEV?'-dev':'');",
    "const DEV=false,KEY='reel-fortune-itch-v1';")
rep('Remaster preview ' + build + ' &middot; separate save', 'v' + build)
# skip the GitHub Pages auto-reload check (itch.io serves a fixed upload)
rep("(async()=>{try{if(location.protocol=='file:')return;", "(async()=>{try{if(1)return;")

d = os.path.join(out, 'reel-fortune-itch')
shutil.rmtree(d, ignore_errors=True)
os.makedirs(os.path.join(d, 'lib')); os.makedirs(os.path.join(d, 'fonts'))
open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(s)
shutil.copytree(os.path.join(R, 'assets'), os.path.join(d, 'assets'))
fd = os.path.join(R, 'tools', 'test', 'fonts')
css = []
for f in sorted(os.listdir(fd)):
    if f.startswith(('pixelify', 'nunito')) and f.endswith('.woff2'):
        shutil.copy(os.path.join(fd, f), os.path.join(d, 'fonts', f))
        fam = 'Pixelify Sans' if f.startswith('pixelify') else 'Nunito'
        w = re.search(r'-(\d00)-', f).group(1)
        css.append(f"@font-face{{font-family:'{fam}';font-weight:{w};font-display:swap;src:url({f}) format('woff2')}}")
# the fontsource latin subsets map the 'fi' ligature to a wrong glyph ('file' shows as 'Ale'), so turn ligatures off
css.append('*{font-variant-ligatures:none!important;font-feature-settings:"liga" 0,"clig" 0!important}')
open(os.path.join(d, 'fonts', 'fonts.css'), 'w').write('\n'.join(css) + '\n')
t = tempfile.mkdtemp()
subprocess.run(['npm', 'pack', 'three@0.128.0', '--silent'], cwd=t, check=True, stdout=subprocess.DEVNULL)
subprocess.run(['tar', 'xzf', 'three-0.128.0.tgz', 'package/build/three.min.js',
                'package/examples/js/loaders/GLTFLoader.js', 'package/LICENSE'], cwd=t, check=True)
shutil.copy(os.path.join(t, 'package/build/three.min.js'), os.path.join(d, 'lib'))
shutil.copy(os.path.join(t, 'package/examples/js/loaders/GLTFLoader.js'), os.path.join(d, 'lib'))
shutil.copy(os.path.join(t, 'package/LICENSE'), os.path.join(d, 'lib', 'THREE-LICENSE.txt'))
open(os.path.join(d, 'CREDITS.txt'), 'w').write(
    "Reel Fortune\n\nthree.js r128 (MIT License, see lib/THREE-LICENSE.txt)\n"
    "PeerJS 1.5.4 for online co-op (MIT License), loaded from a CDN when co-op starts\n"
    "Fonts: Pixelify Sans and Nunito (SIL Open Font License 1.1)\n"
    "All 3D models, textures, music and sound effects are original to the game.\n")
z = os.path.join(out, f'reel-fortune-itch-{build}.zip')
if os.path.exists(z): os.remove(z)
with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
    for root, _, files in os.walk(d):
        for f in sorted(files):
            p = os.path.join(root, f); zf.write(p, os.path.relpath(p, d))
print('build', build, '->', z, os.path.getsize(z) // 1024, 'KB')
