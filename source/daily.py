"""Extend v0.6 GLBs. Rigid articulated parts, not skinned mesh. Run once after animate.py."""
import json,struct,math
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as R
ROOT=Path(__file__).resolve().parents[1]/'assets/models'
def build(path,held):
 b=path.read_bytes();n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);data=bytearray(b[28+n:28+n+j['buffers'][0]['byteLength']]);nodes=j['nodes'];names={x['name']:i for i,x in enumerate(nodes)}
 if 'ElbowRig1' in names:raise ValueError('rebuild v0.6 first')
 root=names['RigRoot']; identity=[0,0,0,1]
 def pivot(name,p,children,parent):
  i=len(nodes);names[name]=i;nodes.append({'name':name,'translation':list(p),'children':children});nodes[parent]['children'].append(i)
  for c in children:
   nodes[parent]['children'].remove(c);nodes[c]['translation']=(np.array(nodes[c].get('translation',[0,0,0]))-p).tolist()
  return i
 for s in (-1,1):
  a=names[f'ArmRig{s}']; ap=np.array(nodes[a]['translation']); elbow=np.array([s*(.065 if held else .087),.079 if held else .065,.081 if held else .035]); wrist=np.array([s*(.044 if held else .085),.083 if held else .042,.112 if held else .045]); e=pivot(f'ElbowRig{s}',elbow-ap,[names[f'Cuff{s}'],names[f'Hand{s}']],a);pivot(f'WristRig{s}',wrist-elbow,[names[f'Hand{s}']],e)
 if held:
  c=names['CupRig'];nodes[root]['children'].remove(c);nodes[0]['children'].append(c)
 def read(k):
  a=j['accessors'][k];v=j['bufferViews'][a['bufferView']];w={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']];return np.frombuffer(data,dtype='<f4',count=a['count']*w,offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,w).copy()
 def acc(a):
  a=np.asarray(a,dtype='<f4');data.extend(b'\0'*((-len(data))%4));o=len(data);data.extend(a.tobytes());v=len(j['bufferViews']);j['bufferViews'].append({'buffer':0,'byteOffset':o,'byteLength':a.nbytes});k=len(j['accessors']);j['accessors'].append({'bufferView':v,'componentType':5126,'count':len(a),'type':{1:'SCALAR',3:'VEC3',4:'VEC4'}[a.shape[1] if a.ndim==2 else 1],'min':np.atleast_1d(a.min(axis=0)).tolist(),'max':np.atleast_1d(a.max(axis=0)).tolist()});return k
 def q(axis,deg):return R.from_rotvec(np.asarray(axis)*np.deg2rad(deg)).as_quat()
 def rot(n,t,ang,axis=(0,0,1)):return(n,'rotation',t,[q(axis,a) for a in ang])
 def move(n,t,ds):return(n,'translation',t,[np.array(nodes[names[n]]['translation'])+d for d in ds])
 def scale(n,t,vs):return(n,'scale',t,vs)
 def eyes(t,v):return [scale(f'EyeRig{s}',t,[[1,x,1] for x in v]) for s in (-1,1)]
 # Full pose tracks keep unanimated properties from leaking between clips.
 keys={(c['target']['node'],c['target']['path']) for a in j['animations'] for c in a['channels']}
 for s in (-1,1):
  for name in [f'ArmRig{s}',f'ElbowRig{s}',f'WristRig{s}']:keys.update((names[name],p) for p in ('translation','rotation'))
 keys.update((root,p) for p in ('translation','rotation','scale'))
 if held:keys.update((names['CupRig'],p) for p in ('translation','rotation','scale'))
 def clip(name,tracks):
  j['animations']=[a for a in j['animations'] if a['name']!=name];a={'name':name,'samplers':[],'channels':[]};duration=max(t[-1] for _,_,t,_ in tracks);present=set()
  def add(i,p,t,v):
   k=len(a['samplers']);a['samplers'].append({'input':acc(t),'output':acc(v),'interpolation':'LINEAR'});a['channels'].append({'sampler':k,'target':{'node':i,'path':p}});present.add((i,p))
  for name,p,t,v in tracks:add(names[name],p,t,v)
  if held and name in ('Idle','Dance','Think','Appear'):
   # Move the independent cup with the actor for upright actions.
   from scipy.spatial.transform import Slerp
   t=sorted(set(x for nn,pp,ts,vv in tracks if nn=='RigRoot' for x in ts))
   if t:
    def sample(prop,default):
     tr=next(((ts,vv) for nn,pp,ts,vv in tracks if nn=='RigRoot' and pp==prop),None)
     if tr is None:return np.tile(default,(len(t),1))
     ts,vv=tr;vv=np.array(vv)
     if prop=='rotation':return Slerp(ts,R.from_quat(vv))(np.clip(t,ts[0],ts[-1])).as_quat()
     return np.array([np.interp(t,ts,vv[:,k]) for k in range(vv.shape[1])]).T
    rr=sample('rotation',identity);sc=sample('scale',[1,1,1]);mv=sample('translation',[0,0,0]);cp=np.array(nodes[names['CupRig']]['translation']);add(names['CupRig'],'translation',t,(R.from_quat(rr).apply(sc*cp)+mv).tolist());add(names['CupRig'],'rotation',t,rr.tolist());add(names['CupRig'],'scale',t,sc.tolist())
  for i,p in sorted(keys-present):
   default=nodes[i].get(p,identity if p=='rotation' else [1,1,1] if p=='scale' else [0,0,0]);add(i,p,[0,duration],[default,default])
  j['animations'].append(a)
 # Ground support for body rotation: sample actual mesh vertices in rest coordinates.
 parent={c:i for i,node in enumerate(nodes) for c in node.get('children',[])}; pts=[]
 for i,node in enumerate(nodes):
  if 'mesh' not in node or node['name'].startswith('Mug_'):continue
  tr=np.zeros(3);k=i
  while k in parent:tr+=nodes[k].get('translation',[0,0,0]);k=parent[k]
  for p in j['meshes'][node['mesh']]['primitives']:pts.append(read(p['attributes']['POSITION'])+tr)
 pts=np.concatenate(pts);ground=float(pts[:,1].min())
 def rest(t,angles,breath=None):
  ss=np.array(breath if breath else [[1,1,1]]*len(t));dy=[ground-(R.from_quat(q((0,0,1),a)).apply(pts*s)[:,1].min()) for a,s in zip(angles,ss)];return [rot('RigRoot',t,angles),move('RigRoot',t,[[0,y,0] for y in dy]),scale('RigRoot',t,ss.tolist())]
 # Cup remains a separate sibling; parked position is constant across lying clips.
 park=np.array([.145,-.052,.015]);
 def parked(t):return [move('CupRig',t,[park]*len(t))] if held else []
 def arms(t,ds,ang=None):
  tr=[]
  for s in (-1,1):
   tr.append(move(f'ArmRig{s}',t,[[s*x,y,z] for x,y,z in ds]));
   if ang:tr.extend([rot(f'ElbowRig{s}',t,ang,(1,0,0)),rot(f'WristRig{s}',t,[-a*.5 for a in ang],(1,0,0))])
  return tr
 released=[.035,-.015,-.035]
 def release(t):return arms(t,[released]*len(t)) if held else []
 t=[0,.4,.8,1.2,1.6];ang=[0,22,45,68,90];clip('LieDown',rest(t,ang)+parked(t)+release(t));clip('GetUp',rest(t,ang[::-1])+parked(t)+release(t));t=[0,.8,1.6,2.4,3.2];clip('Rest',rest(t,[90]*5,[[1,1,1],[1.01,1.015,1.01],[1,1,1],[1.01,1.015,1.01],[1,1,1]])+parked(t)+release(t)+eyes([0,1.9,2.05,2.2,3.2],[.3,.3,.04,.3,.3]));clip('ParkedIdle',[*parked([0,3]),*release([0,3]),*eyes([0,2.4,2.5,2.65,3],[1,1,.04,1,1])])
 if held:
  t=[0,.5,1,1.4,1.8,2.2]; ds=[np.zeros(3),[.04,.015,0],[.1,-.015,.02],park,park,park];a=[np.zeros(3),[.025,.015,0],[.055,-.015,.02],[.07,-.052,.015],released,released];tr=[move('CupRig',t,ds),*arms(t,a,[0,-8,-14,-10,0,0])];clip('PutDown',tr);clip('PickUp',[(n,p,t,list(v)[::-1]) for n,p,t,v in tr]);clip('Regrip',arms([0,.3,.6,.9,1.2],[[0,0,0],[.01,0,0],[0,.005,0],[.008,0,0],[0,0,0]],[0,8,0,-5,0]));
  t=[0,.5,1,1.5,2.1,2.6,3];d=[[0,0,0],[0,.019,-.003],[0,.034,-.012],[0,.034,-.012],[0,.034,-.012],[0,.015,-.004],[0,0,0]];clip('Drink',[move('CupRig',t,d),rot('CupRig',t,[0,-5,-15,-20,-15,-5,0],(1,0,0)),*arms(t,d,[0,-5,-10,-12,-10,-4,0]),*eyes(t,[1,.7,.12,.06,.12,.7,1])])
 # gestures with cup parked for held model
 for name,ds,angles in [('ChinRest',[[0,0,0],[0,.04,.025],[0,.04,.025],[0,0,0]],[0,-20,-20,0]),('CrossArms',[[0,0,0],[-.025,.015,.03],[-.025,.015,.03],[0,0,0]],[0,-12,-12,0])]:
  t=[0,.55,1.8,2.4];tr=parked(t)
  for s in (-1,1):
   base=np.array(released if held else [0,0,0]);d=[base+np.array(v)*(1 if name=='CrossArms' or s==-1 else 0) for v in ds];tr.extend([move(f'ArmRig{s}',t,[[s*x,y,z] for x,y,z in d]),rot(f'ElbowRig{s}',t,angles if name=='CrossArms' or s==-1 else [0]*4,(1,0,0))]);
  clip(name,tr)
 # Preserve old animations, add missing default pose channels. Cup stays upright in old dance/think.
 for a in list(j['animations']):
  if len(a['channels'])==len(keys):continue
  tr=[]
  for c in a['channels']:
   s=a['samplers'][c['sampler']];tr.append((nodes[c['target']['node']]['name'],c['target']['path'],read(s['input']).ravel().tolist(),read(s['output']).tolist()))
  clip(a['name'],tr)
 j['buffers'][0]['byteLength']=len(data);jb=json.dumps(j,separators=(',',':')).encode();jb+=b' '*((-len(jb))%4);data.extend(b'\0'*((-len(data))%4));path.write_bytes(struct.pack('<4sII',b'glTF',2,28+len(jb)+len(data))+struct.pack('<I4s',len(jb),b'JSON')+jb+struct.pack('<I4s',len(data),b'BIN\0')+data);print(path.name,len(j['animations']),len(data))
if __name__=='__main__':
 for n in ['mogusaku','mogusaku_mug']:build(ROOT/(n+'.glb'),n.endswith('_mug'))
