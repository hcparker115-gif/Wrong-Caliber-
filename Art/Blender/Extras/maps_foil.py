"""Dedicated salvage brass, foil-backed glass fibre, and amber smoke tint."""
import cv2,numpy as np
from pathlib import Path
cv2.setNumThreads(1)
d=Path(__file__).resolve().parents[2]/'ExportExtras/Maps/Foundry'
def src(k):return cv2.imread(str(d/('T_Foundry_'+k+'.png')),-1)
def save(k,a):cv2.imwrite(str(d/('T_Foundry_'+k+'.png')),a,[cv2.IMWRITE_PNG_COMPRESSION,2])
rng=np.random.default_rng(822)
def f(n):return cv2.resize(rng.standard_normal((n,n),dtype='f'),(512,512),interpolation=cv2.INTER_CUBIC)
def rgb(a):return np.clip(a,0,255).astype('uint8')
def sat(a):return np.clip(a,0,1)
a=src('BaseColor')
for k in (5,6):
 q=a[512:1024,512*(k-4):512*(k-3)]
 dirty=sat(.3*f(11)+.37*f(41)+.23*f(119)+.14*f(500)+.21)
 q[:]=rgb(q*(.88-.54*dirty[:,:,None])+np.array([28,31,17])*dirty[:,:,None]+(f(400)*9+f(60)*6)[:,:,None])
save('Salvage',a)
a=src('BaseColor');r=src('Roughness');m=src('Metallic');n=src('Normal')
y,x=np.mgrid[0:512,0:512].astype('f')
grain=np.sin(x*1.53+f(6))*np.cos(y*1.45+f(10))
chips=sat(f(18)*.4+f(67)*.32+f(200)*.25+f(510)*.19-.55)
fold=np.abs(f(13))+.57*np.abs(f(39))+.21*f(88)
light=f(11)*8+f(41)*12+f(501)*12+grain*22
q=np.s_[1536:2048,1024:1536]
a[q]=rgb((light+fold*12)[:,:,None]+np.array([106,119,129])+np.array([-68,-40,-6])*chips[:,:,None])
r[q]=rgb(114+light*.94);m[q]=rgb(175-99*chips)
v,u=np.gradient(fold*.94+grain*.29+f(512)*.101)
norm=np.stack([np.ones_like(x),v,-u],2)
n[q]=rgb(127.5+127.5*norm/np.linalg.norm(norm,axis=2,keepdims=True))
q=np.s_[512:1024,1536:2048]
amber=np.exp(-((x-256)/141)**2-((y-456)/109)**2)*sat(.85+.10*f(32)+.09*f(200))
a[q]=rgb(a[q]*.76+np.array([0,74,146])*amber[:,:,None])
for k,v in zip(['Foil','Foil_Roughness','Foil_Metallic','Foil_Normal'],[a,r,m,n]):save(k,v)
