import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
rng=np.random.default_rng(7); N=1024
def noise(s,oct=5):
    out=np.zeros((N,N))
    for o in range(oct):
        k=2**(o+2); g=rng.random((k,k))
        im=Image.fromarray((g*255).astype('uint8')).resize((N,N),Image.BICUBIC)
        out+=np.asarray(im)/255/(2**o)
    return out/out.max()
n1=noise(1); n2=noise(2)
scr=(rng.random((N,N))>0.9992).astype(float)
scr=np.asarray(Image.fromarray((scr*255).astype('uint8')).filter(ImageFilter.MaxFilter(5)))/255
wear=np.clip((n2-0.62)*4,0,1)*0.8+scr*0.5
wear=np.clip(wear,0,1)
paint=np.array([74,84,60])/255.  # olive drab
steel=np.array([120,122,124])/255.
base=paint[None,None,:]*(0.8+0.3*n1[...,None])
rust=np.array([110,58,28])/255.
alb=base*(1-wear[...,None])+steel*(0.6+0.4*n1[...,None])*wear[...,None]
rustm=np.clip((noise(3)-0.7)*5,0,1)*wear
alb=alb*(1-rustm[...,None]*0.7)+rust*rustm[...,None]*0.7
# grime streaks
streak=np.asarray(Image.fromarray((noise(4)*255).astype('uint8')).resize((N//8,N)).resize((N,N)))/255
alb*= (1-0.25*np.clip(streak-0.5,0,1)*2)[...,None]
# stencil
img=Image.fromarray((np.clip(alb,0,1)*255).astype('uint8'));d=ImageDraw.Draw(img)
try: f=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",96)
except Exception: f=ImageFont.load_default()
d.text((60,80),"ZODIAC",font=f,fill=(215,205,170)); d.text((60,200),"SUPPLY-07",font=f,fill=(215,205,170))
d.rectangle((60,330,400,350),fill=(200,170,40))
a=np.asarray(img).astype(float)
a=a*(1-0.5*wear[...,None]*(np.asarray(img).sum(2)>500)[...,None])  # chip stencil
Image.fromarray(np.clip(a,0,255).astype('uint8')).save("textures/crate_albedo.png")
rough=np.clip(0.55+0.3*n1+0.25*wear,0,1)
metal=np.clip(wear*0.9,0,1)
Image.fromarray((rough*255).astype('uint8')).save("textures/crate_roughness.png")
Image.fromarray((metal*255).astype('uint8')).save("textures/crate_metallic.png")
h=n1*0.4+n2*0.3-wear*0.3
gx,gy=np.gradient(h*12)
nm=np.stack([-gx,-gy,np.ones_like(h)],-1); nm/=np.linalg.norm(nm,axis=2,keepdims=True)
Image.fromarray(((nm*0.5+0.5)*255).astype('uint8')).save("textures/crate_normal.png")
# glTF ORM: R=ao,G=rough,B=metal
orm=np.stack([np.full_like(h,0.9),rough,metal],-1)
Image.fromarray((orm*255).astype('uint8')).save("textures/crate_orm.png")
