import numpy as np, trimesh as t
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
from trimesh.visual.material import PBRMaterial
from trimesh.visual.texture import TextureVisuals
P=Path(__file__).resolve().parents[1]/'assets/models'; P.mkdir(parents=True,exist_ok=True)
# metres, Y up, +Z front. Procedural plush approximation.
B='#aa7146'; C='#f2d3a1'; J='#2860b5'; L='#3875ca'; D='#4b3023'; G='#83b52e'; W='#fffdf5'; R='#e9977c'
rng=np.random.default_rng(32); mats={}
def material(c,kind='plain'):
 key=(c,kind)
 if key in mats:return mats[key]
 rgb=np.array([int(c[i:i+2],16) for i in (1,3,5)])
 kw=dict(baseColorFactor=[*rgb,255],roughnessFactor=.85 if kind!='ceramic' else .25,doubleSided=True)
 if kind in ('fur','cloth'):
  n=256; y,x=np.indices((n,n)); noise=rng.normal(0,6,(n,n)); noise+=3*np.sin(x*2.1)+2*np.cos(y*2.5) if kind=='cloth' else 2*np.sin(x*1.4+y*.4)
  a=np.uint8(np.clip(rgb[None,None,:]+noise[:,:,None],0,255)); kw['baseColorTexture']=Image.fromarray(a); kw['baseColorFactor']=[255]*4
  dy,dx=np.gradient(noise/18); normal=np.stack([-dx,-dy,np.ones_like(dx)],-1);normal/=np.linalg.norm(normal,axis=-1,keepdims=True);kw['normalTexture']=Image.fromarray(np.uint8((normal*.5+.5)*255))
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
 q=(y-.111)/.111;return max(0.0001,1-q*q)**.52*(1-.12*q)
def bodypoint(a,y,extra=0):
 r=bodyradius(y);return np.array([(.096*r+extra)*np.sin(a),y,(.069*r+extra)*np.cos(a)])
def front(x,y,extra=0):
 r=bodyradius(y);return .069*r*np.sqrt(max(.01,1-(x/(.096*r))**2))+extra
def patch(s,n,x,y,rx,ry,c,depth=.002,tilt=0,kind='plain',shape='ellipse'):
 def fn(u,v):
  a=u*2*np.pi; xx=rx*v*np.cos(a); yy=ry*v*np.sin(a)
  if shape=='eye': yy=min(yy,ry*.18+xx*.12)
  X=x+xx*np.cos(tilt)-yy*np.sin(tilt);Y=y+xx*np.sin(tilt)+yy*np.cos(tilt);return [X,Y,front(X,Y,.0025+depth*(1-v*v))]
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
 for txt,y,size in [('KAIZEN',150,56),('or',238,59),('Die',330,85)]:
  font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf',size);d.text((512,y),txt,font=font,fill='#171717',anchor='mm')
 m.visual=TextureVisuals(uv=uv,material=PBRMaterial(baseColorTexture=im,roughnessFactor=.26,doubleSided=True));m.apply_scale(scale);m.apply_translation(offset);s.add_geometry(m,node_name='Mug_body',geom_name='Mug_body')
 a=np.linspace(-np.pi/2,np.pi/2,48);pts=np.c_[.038+.025*np.cos(a),.047+.030*np.sin(a),np.zeros_like(a)]*scale+offset;tube(s,'Mug_handle',pts,.0065*scale,W,'ceramic')
def character(hold=False):
 s=t.Scene();E=lambda n,p,r,c,rot=0,kind='plain',res=2:ell(s,n,p,r,c,rot,kind,res)
 surface(s,'Body',lambda u,v:bodypoint(u*2*np.pi,.001+.22*v),B,'fur',96,48)
 patch(s,'Muzzle',0,.119,.038,.046,C,.008,kind='fur')
 patch(s,'Belly',0,.036,.057,.031,C,.004,kind='fur')
 def coat(u,v):
  a=u*2*np.pi; frontness=max(0,np.cos(a)); bottom=.035+.016*frontness+.009*frontness**12; top=.113-.009*frontness**12;return bodypoint(a,bottom+(top-bottom)*v,.005)
 surface(s,'Jacket',coat,J,'cloth',96,24)
 for end in (0,1):tube(s,'Hem'+str(end),[coat(i/96,end)+np.array([0,0,.0003]) for i in range(97)],.0018,L,'cloth')
 for sign in [-1,1]:
  x=sign*.038; tilt=.10 if sign==-1 else .015
  patch(s,'Eye'+str(sign),x,.163,.026,.017,W,.005,tilt,shape='eye')
  patch(s,'Pupil'+str(sign),x-sign*.005,.164,.011,.012,D,.010,tilt,shape='eye')
  pts=[]
  for q in np.linspace(-.025,.025,20):
   X=x+q;Y=.166+tilt*q+.04*q;pts.append([X,Y,front(X,Y,.010)])
  tube(s,'Lid'+str(sign),pts,.0027,D)
  patch(s,'Cheek'+str(sign),sign*.060,.139,.012,.006,R,.002,tilt)
  for j in range(2):
   y=.132-j*.009;tube(s,f'Whisker{sign}_{j}',[(sign*(.071+k*.004),y+k*.001,front(sign*(.071+k*.004),y,.003)) for k in range(4)],.0017,D)
  E('Foot'+str(sign),(sign*.049,.013,.030),(.031,.016,.031),B,sign*.10,'fur',3)
  for j in (-1,1):tube(s,f'Toe{sign}_{j}',[(sign*.049+j*.010,.013+k*.003,.060-k*.001) for k in range(4)],.00065,D)
  E('Sleeve'+str(sign),(sign*.075,.077,.025 if hold else .009),(.028,.036,.037),J,sign*.28,'cloth',3)
  E('Cuff'+str(sign),(sign*(.059 if hold else .080),.066,.055 if hold else .033),(.024,.022,.017),L,sign*.18,'cloth')
  E('Hand'+str(sign),(sign*(.035 if hold else .079),.068 if hold else .043,.080 if hold else .038),(.018,.022,.016),B,sign*.15,'fur',3)
  # collar tapered shape, surface follows jacket
  def collar(u,v):
   x=sign*(.006+.064*u);y=.100+.014*u-.012*v*(1-u*.45);return [x,y,front(x,y,.009)]
  surface(s,'Collar'+str(sign),collar,L,'cloth',18,5)
  x=sign*.045;y=.078
  def pocket(u,v):
   X=x+(u-.5)*.032;Y=y+(v-.5)*.029+.003*abs(2*u-1)*(1-v);return [X,Y,front(X,Y,.009)]
  surface(s,'Pocket'+str(sign),pocket,J,'cloth',14,8)
  tube(s,'PocketTop'+str(sign),[pocket(i/16,1) for i in range(17)],.0013,L)
  if sign==1:
   surface(s,'NameBadge',lambda u,v:[x+(u-.5)*.024,.084+(v-.5)*.008,front(x+(u-.5)*.024,.084+(v-.5)*.008,.012)],W,nu=8,nv=3)
 tube(s,'Zipper',[[0,y,front(0,y,.009)] for y in np.linspace(.061,.105,18)],.0018,'#244b8a')
 E('ZipperPull',(0,.101,front(0,.101,.012)),(.003,.006,.002),'#c5d0db')
 E('Nose',(0,.151,front(0,.151,.008)),(.010,.008,.008),D,kind='plain',res=3)
 tube(s,'Mouth',[(-.006,.133,front(-.006,.133,.010)),(0,.130,front(0,.130,.011)),(.006,.133,front(.006,.133,.010))],.0014,D)
 E('Tail',(0,.025,-.050),(.012,.012,.013),B,kind='fur')
 E('Stem',(0,.224,0),(.0045,.018,.0045),'#67932c',kind='plain')
 E('LeafL',(-.019,.244,0),(.025,.012,.009),G,-.38,res=3);E('LeafR',(.021,.248,0),(.026,.013,.009),'#95c63d',.48,res=3)
 for sign in (-1,1):tube(s,'LeafVein'+str(sign),[(sign*(.008+.005*k),.237+.002*k,.008) for k in range(5)],.0006,'#739e2b')
 if hold:mug(s,(-.003,.043,.097),.69)
 return s
if __name__=='__main__':
 for name,s in [('mogusaku',character()),('mogusaku_mug',character(True)),('mug',t.Scene())]:
  if name=='mug':mug(s)
  (P/(name+'.glb')).write_bytes(t.exchange.gltf.export_glb(s,include_normals=True));print(name,sum(len(m.faces) for m in s.geometry.values()),s.bounds.tolist())
