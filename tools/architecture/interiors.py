"""Original curtain/fixture atlas. Transparent areas look through to the room shader."""
from pathlib import Path
import math
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

N=128
U,V=np.meshgrid(np.linspace(0,1,N),np.linspace(0,1,N))
palette=['c8c4ae','b5bfbf','e2ded1','e3d8bb','c9bcab','e5ddd2','cbc9bc','b0b3ad',
         'a2a89c','c9986f','a79084','849798','d5ad9d','d9caae','d4d6ce']


def tile(k):
    r=random.Random(725+k)
    def tone():return np.array(list(bytes.fromhex(r.choice(palette))))
    def panel(rgb,value,a):
        x=np.zeros((N,N,4))
        x[:,:,:3]=np.minimum(255,rgb*value[:,:,None])
        x[:,:,3]=255*a
        return Image.fromarray(x.astype('uint8'))
    kind=k%12
    im=Image.new('RGBA',(N,N))
    tint=tone()
    if kind in (0,4,9):
        # Slatted blinds. Slightly dropped on one side.
        phase=V*r.uniform(26,39)+r.uniform(-.15,.15)*U
        bottom=r.uniform(9,33)
        fall=phase%1
        value=(.58+.37*fall)*(.79+.19*V)
        shade=panel(tint,value,(phase<bottom)*.976)
        draw=ImageDraw.Draw(shade)
        for x in (.12,.88):
            draw.line((N*x,0,N*x,N*min(1,bottom/phase[-1,0])),(105,98,90,194))
        im.alpha_composite(shade)
    elif kind not in (3,11):
        # Gathered fabric on either side of the opening.
        centre=r.uniform(.34,.66)
        gap=r.uniform(-.12,.37)
        for s in (-1,1):
            width=(U-centre)*s-gap
            bow=width-.044*np.sin(2*V+1.23)-r.uniform(.01,.26)*V
            pleats=bow*r.uniform(37,85)+1.2*np.sin(5*U+V)
            wave=.21*np.cos(pleats)+.074*np.sin(pleats*2+.8)+.04*np.cos(pleats*.43)
            value=(.73+wave)*(.72+.32*V)
            if kind in (2,5,10):
                value+=.049*np.cos(V*170)+.056*np.cos(U*240)*np.cos(V*102)
            im.alpha_composite(panel(tint,value,(bow>0)*r.uniform(.74,.998)))
        if kind in (2,8):
            shade=panel(tone(),.63+.09*np.cos(U*137),(V<(.121+.012*np.cos(U*21)))*.93)
            im.alpha_composite(shade)
    if k%5 in (0,2):
        draw=ImageDraw.Draw(im)
        for _ in range(r.randint(1,4)):
            x=r.randint(15,N-15)
            bottom=r.randint(118,126)
            h=r.randint(6,14)
            for j in range(14):
                t=r.uniform(-1.1,1.1)
                y=bottom-h
                tx=x+math.sin(t)*r.uniform(5,16)
                ty=y-math.cos(t)*r.uniform(9,27)
                draw.line((x,y,tx,ty),(39,48,32,255))
                a=r.randint(1,4)
                draw.ellipse((tx-a,ty-3,tx+a,ty+3),r.choice(['#344629','#515a30','#223621','#646437']))
            ink=r.choice(['#8c573d','#a19074','#637575','#724e34'])
            draw.polygon([(x-8,bottom-h),(x+8,bottom-h),(x+5,bottom),(x-5,bottom)],ink)
            draw.rectangle((x-8,bottom-h,x+8,bottom-h+1),'#aa8568')
    return im


if __name__=='__main__':
    sheet=Image.new('RGBA',(8*N,8*N))
    for k in range(64):sheet.paste(tile(k),(k%8*N,(7-k//8)*N))
    sheet.save(Path(sys.argv[1])/'Curtains.png')
