# Construit la version en ligne (dossier site/) à partir de index.html (la version Claude).
# Usage : python3 build.py  (fb.js doit déjà être construit avec esbuild depuis fb-src.js)
import os, shutil, json
from PIL import Image, ImageDraw, ImageFont
H=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(H); OUT=os.path.join(ROOT,"site")
os.makedirs(OUT,exist_ok=True)
s=open(os.path.join(ROOT,"index.html")).read()
head_add='''<meta name="theme-color" content="#2a2d32">
<link rel="manifest" href="manifest.webmanifest">
<link rel="apple-touch-icon" href="icon-192.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Volanto">'''
s=s.replace('<meta name="viewport" content="width=device-width,initial-scale=1">','<meta name="viewport" content="width=device-width,initial-scale=1">\n'+head_add,1)
s=s.replace('<script>\n{','<script src="config.js"></script>\n<script src="fb.js"></script>\n<script>\n{',1)
s=s.replace('<title>Carnet de conduite</title>','<title>Volanto</title>',1)
# badge « Powered by Netlify » en bas de l'écran : la barre des pages passe au-dessus
NB="""<style>
:root{--nb:56px}
body{padding-bottom:calc(96px + var(--nb) + env(safe-area-inset-bottom))}
.tabbar{bottom:calc(var(--nb) + env(safe-area-inset-bottom));padding-bottom:6px}
body::after{content:"";position:fixed;left:0;right:0;bottom:0;height:calc(var(--nb) + env(safe-area-inset-bottom));background:var(--card);z-index:19}
.wnav{bottom:calc(84px + var(--nb) + env(safe-area-inset-bottom))}
</style>"""
s=s.replace('</head>',NB+'\n</head>',1)
open(os.path.join(OUT,"index.html"),"w").write(s)
shutil.copy(os.path.join(H,"fb.js"),os.path.join(OUT,"fb.js"))
cfgp=os.path.join(H,"config.js")
if os.path.exists(cfgp): shutil.copy(cfgp,os.path.join(OUT,"config.js"))
json.dump({"name":"Volanto - carnet de conduite accompagnée","short_name":"Volanto","start_url":"./","display":"standalone","background_color":"#1f6feb","theme_color":"#2a2d32","lang":"fr",
 "icons":[{"src":"icon-192.png","sizes":"192x192","type":"image/png"},{"src":"icon-512.png","sizes":"512x512","type":"image/png","purpose":"any maskable"}]},open(os.path.join(OUT,"manifest.webmanifest"),"w"),ensure_ascii=False)
def icon(n):
    S=4*512;im=Image.new("RGB",(S,S),"#1f6feb");d=ImageDraw.Draw(im);k=S/120
    c=60*k;r=36*k;w=int(10*k)
    d.ellipse((c-r-w/2,c-r-w/2,c+r+w/2,c+r+w/2),fill="white");d.ellipse((c-r+w/2,c-r+w/2,c+r-w/2,c+r-w/2),fill="#1f6feb")
    d.ellipse((c-9*k,c-9*k,c+9*k,c+9*k),fill="white")
    d.rectangle((24*k,51*k,51*k,61*k),fill="white");d.rectangle((69*k,51*k,96*k,61*k),fill="white");d.rectangle((55*k,69*k,65*k,96*k),fill="white")
    im.resize((n,n),Image.LANCZOS).save(os.path.join(OUT,f"icon-{n}.png"))
icon(192);icon(512)
open(os.path.join(OUT,"_headers"),"w").write("/*\n  Cache-Control: no-cache\n")
print("ok",sorted(os.listdir(OUT)))
