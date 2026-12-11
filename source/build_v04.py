import numpy as np, trimesh as t
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
from trimesh.visual.material import PBRMaterial
from trimesh.visual.texture import TextureVisuals
P=Path(__file__).resolve().parents[1]/'assets/models'; P.mkdir(parents=True,exist_ok=True)
# metres, Y up, +Z front. Procedural plush approximation.
B='#b77d50'; C='#f4dcb1'; J='#3263b8'; L='#4377cc'; D='#4b3023'; G='#83b52e'; W='#fffdf5'; R='#e9977c'
rng=np.random.default_rng(32); mats={}
def material(c,kind='plain'):
 key=(c,kind)
 if key in mats:return mats[key]
 rgb=np.array([int(c[i:i+2],16) for i in (1,3,5)])
 kw=dict(baseColorFactor=[*rgb,255],roughnessFactor=.85 if kind!='ceramic' else .25,doubleSided=True,metallicFactor=0.0)
 if kind in ('fur','cloth'):
  n=512; y,x=np.indices((n,n)); noise=rng.normal(0,4.0,(n,n)); noise+=2*np.sin(x*2.1)+2*np.cos(y*2.5) if kind=='cloth' else 0.7*np.sin(x*1.4+y*.4)
  a=np.uint8(np.clip(rgb[None,None,:]+noise[:,:,None],0,255)); kw['baseColorTexture']=Image.fromarray(a); kw['baseColorFactor']=[255]*4
  dy,dx=np.gradient(noise/35); normal=np.stack([-dx,-dy,np.ones_like(dx)],-1);normal/=np.linalg.norm(normal,axis=-1,keepdims=True);kw['normalTexture']=Image.fromarray(np.uint8((normal*.5+.5)*255))
 mats[key]=PBRMaterial(**kw);return mats[key]
def add(s,n,m,c,kind='plain',uv=None):
 if uv is None:
  v=m.vertices; q=v-v.mean(0); uv=np.c_[np.arctan2(q[:,0],q[:,2])/(2*np.pi)+.5,(q[:,1]-q[:,1].min())/max(np.ptp(q[:,1]),1e-8)]
 m.visual=TextureVisuals(uv=uv,material=material(c,kind));s.add_geometry(m,node_name=n,geom_name=n)
def ell(s,n,p,r,c,rot=0,kind='plain',res=2):
 m=t.creation.icosphere(subdivisions=res);m.apply_scale(r);m.apply_transform(t.transformations.rotation_matrix(rot,[0,0,1]));m.apply_translation(p);add(s,n,m,c,kind)
def surface(s,n,fn,c,kind='plain',nu=64,nv=24):
 v=np.array([fn(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)]);f=[]
 for j in range(nv):
  for i in range(nu):
   a=j*(nu+1)+i;b=a+nu+1;f.extend([[a,b,a+1],[a+1,b,b+1]])
 m=t.Trimesh(v,f,process=False);
 if n in ('Body','Jacket'):m.invert()
 elif n.startswith(('Eye','Pupil','Muzzle','Belly','Cheek')) and m.face_normals[:,2].mean()<0:m.invert()
 elif n.startswith(('Collar','Pocket','NameBadge')) and m.face_normals[:,2].mean()<0:m.invert()
 add(s,n,m,c,kind,np.array([(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)]))
def tube(s,n,pts,r,c,kind='plain'):
 pts=np.array(pts);v=[];f=[];N=10
 for i,p in enumerate(pts):
  a=pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)];a/=np.linalg.norm(a);ref=np.array([0.,0.,1.]) if abs(a[2])<.9 else np.array([1.,0.,0.]);u=np.cross(a,ref);u/=np.linalg.norm(u);w=np.cross(a,u)
  for j in range(N):v.append(p+r*(u*np.cos(j*2*np.pi/N)+w*np.sin(j*2*np.pi/N)))
 for i in range(len(pts)-1):
  for j in range(N):a=i*N+j;b=i*N+(j+1)%N;f.extend([[a,b,a+N],[b,b+N,a+N]])
 m=t.Trimesh(v,f,process=False);m.fix_normals();add(s,n,m,c,kind)
def bodyradius(y):
 q=(y-.111)/.111;return max(0.0001,1-q*q)**.40*(1+.025*q)
def bodypoint(a,y,extra=0):
 r=bodyradius(y);return np.array([(.103*r+extra)*np.sin(a),y,(.078*r+extra)*np.cos(a)])
def front(x,y,extra=0):
 r=bodyradius(y);return .078*r*np.sqrt(max(.01,1-(x/(.103*r))**2))+extra
def coatfront(x,y,extra=0):
 r=bodyradius(y);return (.078*r+.009)*np.sqrt(max(.01,1-(x/(.103*r+.009))**2))+extra
def patch(s,n,x,y,rx,ry,c,depth=.002,tilt=0,kind='plain',shape='ellipse'):
 def fn(u,v):
  a=u*2*np.pi; xx=rx*v*np.cos(a); yy=ry*v*np.sin(a)
  if shape=='eye': yy=yy if yy<0 else yy*.12
  X=x+xx*np.cos(tilt)-yy*np.sin(tilt);Y=y+xx*np.sin(tilt)+yy*np.cos(tilt);return [X,Y,front(X,Y,.0007+depth*(1-v*v))]
 surface(s,n,fn,c,kind,40,10)
def mug(s,offset=(0,0,0),scale=1):
 prof=[(0,0),(.033,0),(.038,.001),(.04,.004),(.04,.088),(.0395,.092),(.038,.094),(.035,.094),(.0335,.092),(.033,.088),(.033,.013),(.031,.010),(0,.010)]
 prof=[tuple(np.array(a)+(np.array(b)-a)*k/max(1,int(np.ceil(abs(b[1]-a[1])/.0035)))) for a,b in zip(prof[:-1],prof[1:]) for k in range(max(1,int(np.ceil(abs(b[1]-a[1])/.0035))))]+[prof[-1]]
 N=96;v=[];uv=[];f=[]
 for r,y in prof:
  for j in range(N+1):a=2*np.pi*j/N-np.pi;v.append([r*np.sin(a),y,r*np.cos(a)]);uv.append([j/N,y/.094])
 for i in range(len(prof)-1):
  for j in range(N):a=i*(N+1)+j;b=a+N+1;f.extend([[a,b,a+1],[a+1,b,b+1]])
 m=t.Trimesh(v,f,process=False);m.invert();im=Image.new('RGB',(1024,512),'#fffdf7');d=ImageDraw.Draw(im)
 for txt,y,size in [('KAIZEN',154,76),('or',240,67),('Die',322,92)]:
  font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf',size);bb=font.getbbox(txt); layer=Image.new('L',(bb[2]-bb[0]+8,bb[3]-bb[1]+8)); ImageDraw.Draw(layer).text((4-bb[0],4-bb[1]),txt,font=font,fill=255); layer=layer.resize((int(layer.width*.68),layer.height),Image.Resampling.LANCZOS); im.paste('#171717',(512-layer.width//2,y-layer.height//2),layer)
 m.visual=TextureVisuals(uv=uv,material=PBRMaterial(baseColorTexture=im,roughnessFactor=.26,doubleSided=True,metallicFactor=0.0));m.apply_scale(scale);m.apply_translation(offset);s.add_geometry(m,node_name='Mug_body',geom_name='Mug_body')
 a=np.linspace(-np.pi/2,np.pi/2,48);pts=np.c_[.038+.025*np.cos(a),.047+.030*np.sin(a),np.zeros_like(a)]*scale+offset;tube(s,'Mug_handle',pts,.0065*scale,W,'ceramic')
def character(hold=False):
 s=t.Scene();E=lambda n,p,r,c,rot=0,kind='plain',res=2:ell(s,n,p,r,c,rot,kind,res)
 surface(s,'Body',lambda u,v:bodypoint(u*2*np.pi,.00001+.22198*(1-np.cos(np.pi*v))/2),B,'fur',96,48)
 patch(s,'Muzzle',0,.122,.044,.045,C,.0065,kind='fur')
 patch(s,'Belly',0,.036,.064,.033,C,.0025,kind='fur')
 def coat(u,v):
  a=u*2*np.pi; frontness=max(0,np.cos(a)); bottom=.035+.016*frontness+.009*frontness**12; top=.116-.006*frontness**12;return bodypoint(a,bottom+(top-bottom)*v,.005+.004*np.sin(np.pi*v))
 surface(s,'Jacket',coat,J,'cloth',96,24)
 for end in (0,1):tube(s,'Hem'+str(end),[coat(i/96,end)+np.array([0,0,.0003]) for i in range(97)],.0018,L,'cloth')
 for sign in [-1,1]:
  x=sign*.042; tilt=.16 if sign==-1 else -.09
  patch(s,'Eye'+str(sign),x,.167,.027,.017,W,.0025,tilt,shape='eye')
  patch(s,'Pupil'+str(sign),x-sign*.005,.169,.012,.016,D,.0048,tilt,shape='eye')
  pts=[]
  for q in np.linspace(-.025,.025,20):
   X=x+q;Y=.169+tilt*q;pts.append([X,Y,front(X,Y,.004)])
  tube(s,'Lid'+str(sign),pts,.0025,D)
  patch(s,'Cheek'+str(sign),sign*.067,.143,.013,.006,R,.001,tilt)
  for j in range(2):
   y=.132-j*.009;tube(s,f'Whisker{sign}_{j}',[(sign*(.071+k*.004),y+k*.001,front(sign*(.071+k*.004),y,.003)) for k in range(4)],.0017,D)
  E('Foot'+str(sign),(sign*.056,.017,.038),(.028,.017,.030),B,sign*.10,'fur',3)
  for j in (-1,1):tube(s,f'Toe{sign}_{j}',[(sign*.056+j*.010,.017+k*.003,.067-k*.001) for k in range(4)],.00065,D)
  E('Sleeve'+str(sign),(sign*.083,.077,.034 if hold else .015),(.033,.038,.043),J,sign*.28,'cloth',3)
  E('Cuff'+str(sign),(sign*(.065 if hold else .087),.073,.067 if hold else .039),(.025,.024,.023),L,sign*.18,'cloth')
  E('Hand'+str(sign),(sign*(.043 if hold else .087),.073 if hold else .043,.095 if hold else .044),(.020,.024,.021),B,sign*.15,'fur',3)
  # collar tapered shape, surface follows jacket
  def collar(u,v):
   x=sign*(.006+.064*u);y=.109+.008*u-.018*v*(1-u*.35);return [x,y,coatfront(x,y,.0025+.002*np.sin(np.pi*v))]
  surface(s,'Collar'+str(sign),collar,L,'cloth',24,8)
  tube(s,'CollarEdge'+str(sign),[collar(i/24,1) for i in range(25)],.0011,'#285399','cloth')
  x=sign*.046;y=.079
  def pocket(u,v):
   X=x+(u-.5)*.032;Y=y+(v-.5)*.029+.003*abs(2*u-1)*(1-v);return [X,Y,coatfront(X,Y,.0028)]
  surface(s,'Pocket'+str(sign),pocket,L,'cloth',14,8)
  tube(s,'PocketSeam'+str(sign),[pocket(0,1-i/12) for i in range(13)]+[pocket(i/16,0) for i in range(1,17)]+[pocket(1,i/12) for i in range(1,13)],.00065,'#244b89','cloth')
  tube(s,'PocketTop'+str(sign),[pocket(i/16,1) for i in range(17)],.0013,L)
  if sign==1:
   surface(s,'NameBadge',lambda u,v:[x+(u-.5)*.024,.084+(v-.5)*.008,coatfront(x+(u-.5)*.024,.084+(v-.5)*.008,.005)],W,nu=8,nv=3)
 tube(s,'Zipper',[[0,y,coatfront(0,y,.0025)] for y in np.linspace(.061,.105,18)],.0016,'#244b8a')
 for y in np.linspace(.063,.099,17):
  tube(s,'ZipTooth'+str(round(y,4)),[[-.0012,y,coatfront(0,y,.004)],[.0012,y,coatfront(0,y,.004)]],.0004,'#a5b8d3')
 tube(s,'BackSeam',[bodypoint(np.pi,y,.006) for y in np.linspace(.04,.11,24)],.00065,'#28549a');
 E('ZipperPull',(0,.101,coatfront(0,.101,.004)),(.003,.006,.002),'#c5d0db')
 E('Nose',(0,.151,front(0,.151,.008)),(.010,.008,.008),D,kind='plain',res=3)
 tube(s,'Mouth',[(x,.132+.002*(x/.005)**2,front(x,.132+.002*(x/.005)**2,.009)) for x in np.linspace(-.005,.005,13)],.0014,D)
 E('Tail',(0,.029,-.075),(.012,.012,.013),B,kind='fur')
 E('Stem',(0,.224,0),(.0045,.018,.0045),'#67932c',kind='plain')
 E('LeafL',(-.019,.244,0),(.025,.012,.009),G,-.38,res=3);E('LeafR',(.021,.248,0),(.026,.013,.009),'#95c63d',.48,res=3)
 for sign in (-1,1):tube(s,'LeafVein'+str(sign),[(sign*(.008+.005*k),.237+.002*k,.008) for k in range(5)],.0006,'#739e2b')
 if hold:mug(s,(-.003,.048,.114),.76)
 return s
if __name__=='__main__':
 for name,s in [('mogusaku',character()),('mogusaku_mug',character(True)),('mug',t.Scene())]:
  if name=='mug':mug(s)
  (P/(name+'.glb')).write_bytes(t.exchange.gltf.export_glb(s,include_normals=True));print(name,sum(len(m.faces) for m in s.geometry.values()),s.bounds.tolist())
