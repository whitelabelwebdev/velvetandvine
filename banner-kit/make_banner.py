#!/usr/bin/env python3
"""Velvet & Vine daily specials banner.
Usage: python3 make_banner.py [YYYY-MM-DD] [--out DIR]
Picks 1 savoury + 1 sweet + 1 drink, rotating by date, and writes an
Instagram post (1080x1350), a WhatsApp status (1080x1920) and captions."""
import json, sys, os, subprocess, datetime
K=os.path.dirname(os.path.abspath(__file__))
args=[a for a in sys.argv[1:] if not a.startswith('--')]
out=sys.argv[sys.argv.index('--out')+1] if '--out' in sys.argv else os.path.join(K,'out')
if '--out' in sys.argv: args=[a for a in args if a!=out]
d=datetime.date.fromisoformat(args[0]) if args else (datetime.datetime.utcnow()+datetime.timedelta(hours=5,minutes=30)).date()
items=json.load(open(os.path.join(K,'items.json')))
n=d.toordinal()
picks=[items['savoury'][n%len(items['savoury'])],items['sweet'][(n//2)%len(items['sweet'])],items['drink'][(n*3)%len(items['drink'])]]
if os.environ.get('PICKS'):
    allit={x[0]:x for k in ('savoury','sweet','drink') for x in items[k]}
    picks=[allit[x] for x in os.environ['PICKS'].split('|')]
labels=['01 &middot; Savoury','02 &middot; Sweet','03 &middot; Sweet sip']
catof={x[0]:k for k in ('savoury','sweet','drink') for x in items[k]}
lab={'savoury':'Savoury','sweet':'Sweet','drink':'Sweet sip'}
rows=''.join(f'\n    <div class="row"><img src="photos/{p[1]}"><div><span class="n">0{i+1} &middot; {lab[catof[p[0]]]}</span><b>{p[0]}</b><p>{p[2]}</p></div></div>' for i,p in enumerate(picks))
tpl=open(os.path.join(K,'template.html')).read()
combos=items.get('combos',[])
cb=combos[n%len(combos)] if combos else None
combo_html=(f'<div class="combo"><img src="photos/{cb[1]}"><div class="t"><small>Combo offer</small><b>{cb[0]}</b><p>{cb[2]}</p></div><div class="pr"><s>&#8377;{cb[4]}</s><b>&#8377;{cb[3]}</b><i>Save &#8377;{cb[4]-cb[3]}</i></div></div>') if cb else ''
date=f"{d.day} {d.strftime('%b')}"
os.makedirs(out,exist_ok=True)
res=[]
for mode,h,name in [('','1350','Velvet and Vine todays specials Instagram post'),('story','1920','Velvet and Vine todays specials WhatsApp status')]:
    html=tpl.replace('{{COMBO}}',combo_html).replace('{{ROWS}}',rows).replace('{{DATE}}',date).replace('{{MODE}}',mode)
    hp=os.path.join(K,f'_render_{mode or "post"}.html'); open(hp,'w').write(html)
    png=os.path.join(out,name+'.png')
    subprocess.run(['google-chrome','--headless=new','--no-sandbox','--disable-gpu','--hide-scrollbars','--force-device-scale-factor=1',f'--window-size=1080,{h}','--virtual-time-budget=3000',f'--screenshot={png}','file://'+hp],stderr=subprocess.DEVNULL,check=True)
    res.append(png)
Z='https://zomato.onelink.me/xqzv/07jbt4tf'
ig="Today's specials at Velvet & Vine 🌿\n\n"+''.join(f"{p[3]} {p[0]}: {p[2]}\n" for p in picks)+(f"\n🎁 Combo offer: {cb[0]} for just ₹{cb[3]} (save ₹{cb[4]-cb[3]})\n" if cb else "")+f"\nFreshly made when you order 😍\n🛵 Order now on Zomato: {Z}\n⏰ Open every day, 11 AM to 2 AM\n\n#VelvetAndVine #AhmedabadFood #GotaAhmedabad #Jagatpur #AhmedabadFoodies #CloudKitchen #TodaysSpecial"
wa="☕🍫 Today's Specials at Velvet & Vine! 🌿\n\n"+''.join(f"{p[3]} {p[0]}\n" for p in picks)+(f"\n🎁 Combo offer: {cb[0]} for just ₹{cb[3]}\n" if cb else "")+f"\nTreat yourself today! 😍\n🛵 Order Now: {Z}"
cap=os.path.join(out,'captions.txt'); open(cap,'w').write("INSTAGRAM\n\n"+ig+"\n\n-----\n\nWHATSAPP\n\n"+wa+"\n")
print('\n'.join(res+[cap])); print('PICKS:',', '.join(p[0] for p in picks))
