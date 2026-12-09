from PIL import Image, ImageDraw, ImageFont
import random, math, sys
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))   # rode de qualquer pasta: python ferramentas/gerar_alvos.py
F=next(f for f in ['C:/Windows/Fonts/arialbd.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'] if os.path.exists(f))
logo=Image.open('logo_ipgg.jpg').convert('RGBA')
# cor de referência de cada andar: térreo azul, 1º verde, 2º vermelho, 3º amarelo
andares=[('terreo','TÉRREO',(28,63,170),(120,160,255),11,(60,60)),
         ('andar1','1º ANDAR',(0,140,60),(130,215,140),23,(770,60)),
         ('andar2','2º ANDAR',(205,30,35),(255,140,130),37,(60,620)),
         ('andar3','3º ANDAR',(245,190,0),(255,232,130),51,(770,620))]
S=1000
for slug,txt,c1,c2,seed,lpos in andares:
    rnd=random.Random(seed)
    im=Image.new('RGB',(S,S),c1); d=ImageDraw.Draw(im)
    pal=[c2,(255,255,255),(20,20,20),tuple(min(255,v+90) for v in c1),tuple(v//2 for v in c1)]
    for i in range(520):
        x,y=rnd.randint(-20,S+20),rnd.randint(-20,S+20); r=rnd.randint(10,55)
        col=rnd.choice(pal); t=rnd.randint(0,4); a=rnd.random()*6.28
        if t==0: d.ellipse((x-r,y-r,x+r,y+r),fill=col)
        elif t==1: d.polygon([(x+r*math.cos(a+k*1.5708),y+r*math.sin(a+k*1.5708)) for k in range(4)],fill=col)
        elif t==2: d.polygon([(x+r*math.cos(a+k*2.094),y+r*math.sin(a+k*2.094)) for k in range(3)],fill=col)
        elif t==3: d.line([(x,y),(x+r*2*math.cos(a),y+r*2*math.sin(a))],fill=col,width=rnd.randint(6,14))
        else: d.polygon([(x+r*(1 if k%2==0 else .45)*math.cos(a+k*0.6283),y+r*(1 if k%2==0 else .45)*math.sin(a+k*0.6283)) for k in range(10)],fill=col)
    # versão só com a estampa (fundo da página e topo das placas)
    im.resize((600,600)).save(f'../assets/alvos/{slug}_fundo.png', optimize=True)
    # faixa central com o nome do andar
    d.rounded_rectangle((130,380,870,620),radius=36,fill=(255,255,255),outline=(20,20,20),width=10)
    f=ImageFont.truetype(F,120 if len(txt)<8 else 108)
    w=d.textlength(txt,font=f); d.text(((S-w)/2,430),txt,font=f,fill=c1,stroke_width=7 if seed==51 else 4,stroke_fill=(20,20,20))
    # logo (posição diferente em cada andar)
    lg=logo.resize((170,253)); x,y=lpos
    d.rounded_rectangle((x-12,y-12,x+182,y+265),radius=14,fill=(255,255,255),outline=(20,20,20),width=6)
    im.paste(lg,(x,y),lg)
    im.save(f'../assets/alvos/{slug}.png'); pass
