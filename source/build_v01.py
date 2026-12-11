import numpy as np, trimesh as t
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
from trimesh.visual.material import PBRMaterial
from trimesh.visual.texture import TextureVisuals
P=Path(__file__).resolve().parents[1]/'assets/models'
P.mkdir(parents=True,exist_ok=True)
# Y up, +Z front; dimensions in metres
brown='#b97850'; cream='#ffe0ad'; blue='#356bc1'; light='#4b80d2'; dark='#513326'; green='#8fbd43'; pink='#ef947e'; white='#fffaf3'
def mat(m,c):
 m.visual=TextureVisuals(material=PBRMaterial(baseColorFactor=np.array([int(c[i:i+2],16) for i in (1,3,5)]+[255],dtype=np.uint8),roughnessFactor=.75));return m
def ell(s,n,p,r,c,rot=0):
 m=t.creation.uv_sphere(count=[18,12]);m.apply_scale(r);m.apply_transform(t.transformations.rotation_matrix(rot,[0,0,1]));m.apply_translation(p);s.add_geometry(mat(m,c),node_name=n,geom_name=n)
def tube(s,n,pts,r,c):
 for i,(a,b) in enumerate(zip(pts[:-1],pts[1:])):
  m=t.creation.cylinder(radius=r,segment=[a,b],sections=12);s.add_geometry(mat(m,c),node_name=f'{n}_{i}',geom_name=f'{n}_{i}')
def mug(s,offset=(0,0,0),scale=1):
 # surface of revolution: bottom, outer, rim, inner and inner floor
 prof=[(0,0),(.034,0),(.039,.003),(.04,.008),(.04,.087),(.039,.092),(.036,.094),(.033,.092),(.032,.087),(.032,.012),(.029,.009),(0,.009)]
 N=96; vs=[];uv=[]
 for r,y in prof:
  for j in range(N+1):
   a=2*np.pi*j/N-np.pi;vs.append([r*np.sin(a),y,r*np.cos(a)]);uv.append([j/N,y/.094])
 faces=[]
 for k in range(len(prof)-1):
  for j in range(N):
   a=k*(N+1)+j;b=a+N+1;faces.extend([[a,a+1,b],[a+1,b+1,b]])
 m=t.Trimesh(vertices=vs,faces=faces,process=False);m.fix_normals();im=Image.new('RGB',(1024,512),'#fffaf3');d=ImageDraw.Draw(im);font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
 for txt,y,size in [('KAIZEN',115,63),('or',205,59),('Die',290,80)]:
  f=ImageFont.truetype(font,size);d.text((512,y),txt,font=f,fill='#171717',anchor='mm')
 m.visual=TextureVisuals(uv=uv,material=PBRMaterial(baseColorTexture=im,roughnessFactor=.28));m.apply_scale(scale);m.apply_translation(offset);s.add_geometry(m,node_name='Mug_body',geom_name='Mug_body')
 # elliptical C handle, endpoints embedded in cup wall
 a=np.linspace(-np.pi/2,np.pi/2,40); centers=np.c_[.038+.025*np.cos(a),.048+.031*np.sin(a),np.zeros_like(a)];v=[];f=[];K=16
 for i,p in enumerate(centers):
  tangent=np.array([-.025*np.sin(a[i]),.031*np.cos(a[i]),0]); tangent/=np.linalg.norm(tangent); normal=np.array([tangent[1],-tangent[0],0]);
  for j in range(K):
   q=2*np.pi*j/K;v.append(p+.0065*(normal*np.cos(q)+np.array([0,0,1])*np.sin(q)))
 for i in range(len(a)-1):
  for j in range(K):
   x=i*K+j;y=i*K+(j+1)%K;f.extend([[x,y,x+K],[y,y+K,x+K]])
 f.extend([[0,j+1,j] for j in range(1,K-1)]);last=(len(a)-1)*K;f.extend([[last,last+j,last+j+1] for j in range(1,K-1)])
 h=t.Trimesh(vertices=v,faces=f,process=False);h.fix_normals();h.apply_scale(scale);h.apply_translation(offset);s.add_geometry(mat(h,white),node_name='Mug_handle',geom_name='Mug_handle')
def character(hold=False):
 s=t.Scene(); E=lambda n,p,r,c,rot=0:ell(s,n,p,r,c,rot)
 E('body',(0,.099,0),(.087,.095,.063),brown);E('belly',(0,.058,.045),(.056,.052,.026),cream)
 E('jacket',(0,.076,-.006),(.091,.047,.066),blue);E('belly_visible',(0,.035,.045),(.055,.025,.029),cream)
 E('head',(0,.143,.005),(.086,.076,.065),brown);E('muzzle',(0,.121,.061),(.044,.042,.017),cream)
 for sign in [-1,1]:
  x=sign*.032
  E(f'eye{sign}',(x,.158,.058),(.023,.014,.008),white,sign*.12);E(f'pupil{sign}',(x-sign*.004,.161,.066),(.009,.01,.004),dark)
  # upper lid overlays eye for sleepy expression
  E(f'lid{sign}',(x,.169,.064),(.024,.008,.009),brown,sign*.12)
  E(f'cheek{sign}',(sign*.055,.132,.056),(.016,.009,.005),pink,sign*.12)
  for j in range(2):tube(s,f'whisker{sign}_{j}',[(sign*.076,.132-j*.009,.036),(sign*.091,.135-j*.009,.038)],.002,dark)
  E(f'foot{sign}',(sign*.045,.015,.035),(.031,.015,.035),brown)
  E(f'arm{sign}',(sign*.075,.079,.025),(.029,.038,.036),blue,sign*.3)
  E(f'hand{sign}',(sign*(.041 if hold else .066),.075,.081 if hold else .051),(.019,.021,.019),brown)
  E(f'collar{sign}',(sign*.04,.111,.048),(.044,.009,.012),light,sign*.30)
 E('nose',(0,.143,.079),(.011,.008,.007),dark)
 tube(s,'mouth',[(-.009,.129,.078),(0,.124,.080),(.009,.129,.078)],.0016,dark)
 E('pocket',(.047,.075,.055),(.024,.019,.007),light);E('badge',(.047,.081,.062),(.017,.004,.002),'#ffdc65')
 for y in [.078,.058]: E('button'+str(y),(0,y,.064),(.004,.004,.003),'#ffcf43')
 E('stem',(0,.224,.003),(.004,.018,.004), '#67963c');E('leafL',(-.019,.241,.003),(.024,.012,.009),green,-.40);E('leafR',(.019,.245,.003),(.025,.012,.009),green,.52)
 if hold:mug(s,(-.005,.046,.101),.65)
 return s
for name,s in [('mogusaku',character()),('mogusaku_mug',character(True)),('mug',t.Scene())]:
 if name=='mug':mug(s)
 (P/(name+'.glb')).write_bytes(s.export(file_type='glb'))
 print(name,len(s.geometry),sum(len(m.faces) for m in s.geometry.values()),s.bounds.tolist())
