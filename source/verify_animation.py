from pathlib import Path
import struct,json,numpy as np
p=Path(__file__).resolve().parents[1]/'assets/models'
for name,count in [('mogusaku',18),('mogusaku_mug',22)]:
 b=(p/(name+'.glb')).read_bytes();magic,ver,total=struct.unpack_from('<4sII',b);assert magic==b'glTF' and ver==2 and total==len(b);n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);data=b[28+n:];nodes=j['nodes'];assert len(j['animations'])==count
 parents={}
 for i,node in enumerate(nodes):
  for c in node.get('children',[]):assert c not in parents;parents[c]=i
 for i,node in enumerate(nodes):
  if 'mesh' not in node:continue
  pos=np.zeros(3);k=i;seen=set()
  while True:
   assert k not in seen;seen.add(k);pos+=nodes[k].get('translation',[0,0,0]);
   if k not in parents:break
   k=parents[k]
  assert np.allclose(pos,0),node['name']
 def read(k):
  a=j['accessors'][k];v=j['bufferViews'][a['bufferView']];s=v.get('byteOffset',0)+a.get('byteOffset',0);w={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']];assert a['componentType']==5126;assert s+a['count']*w*4<=len(data);return np.frombuffer(data,dtype='<f4',count=a['count']*w,offset=s).reshape(-1,w)
 for a in j['animations']:
  paths=set()
  for c in a['channels']:
   t=c['target'];assert 0<=t['node']<len(nodes);key=(t['node'],t['path']);assert key not in paths;paths.add(key);s=a['samplers'][c['sampler']];x,y=read(s['input']),read(s['output']);assert len(x)==len(y) and np.all(np.diff(x[:,0])>0) and np.isfinite(y).all();
   if t['path']=='rotation':assert np.allclose(np.linalg.norm(y,axis=1),1,atol=1e-6)
   if t['path']=='scale':assert (y>0).all()
 print(name, '静止位置維持・階層・全クリップの時刻/値/回転検査合格',count,'clips',len(b),'bytes')
