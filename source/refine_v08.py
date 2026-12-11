"""Adjust expression extremes and parked cup clearance in v0.7 GLBs, preserving geometry."""
import json,struct
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
root=Path(__file__).resolve().parents[1]/'assets/models'
for p in [root/'mogusaku.glb',root/'mogusaku_mug.glb']:
 b=p.read_bytes();n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);data=bytearray(b[28+n:]);names=j['nodes']; edits=0
 def view(i):
  a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];w={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']];return np.frombuffer(data,dtype='<f4',count=a['count']*w,offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,w)
 for a in j['animations']:
  name=a['name']
  for c in a['channels']:
   t=c['target'];node=names[t['node']]['name'];prop=t['path'];s=a['samplers'][c['sampler']];y=view(s['output']);x=view(s['input']).ravel();changed=False
   if name in ('Sharp','Idea','Satisfied','Troubled','Shy'):
    if node.startswith('EyeRig') and prop=='scale':
     target={'Sharp':.78,'Idea':1.25,'Satisfied':.30,'Troubled':.87 if node.endswith('-1') else 1.08,'Shy':.14}[name];y[:,1]=1+(target-1)*x/x[-1];changed=True
    if node.startswith('EyeRig') and prop=='rotation':
     y[:]=Rotation.from_rotvec(Rotation.from_quat(y.copy()).as_rotvec()*.55).as_quat();changed=True
    if node=='MouthRig' and prop=='scale':y[:,1]=1+(y[:,1]-1)*.35;changed=True
    if node.startswith('CheekRig') and prop=='scale':y[:,:2]=1+(y[:,:2]-1)*.5;changed=True
   if name=='Talk' and node=='MouthRig' and prop=='scale':y[:,1]=1+(y[:,1]-1)*.45;changed=True
   if name=='Drink' and node=='CupRig' and prop=='rotation':y[:]=Rotation.from_rotvec(Rotation.from_quat(y.copy()).as_rotvec()*.65).as_quat();changed=True
   if node=='CupRig' and prop=='translation' and name in ('PutDown','PickUp','LieDown','GetUp','Rest','ParkedIdle','ChinRest','CrossArms'):
    # shift parked cup forward, away from the lying body; preserve held position and smooth travel
    base=np.array(names[t['node']]['translation']); weight=np.clip((y[:,0]-base[0])/.145,0,1);y[:,0]+=.018*weight;y[:,2]+=.055*weight;changed=True
   if changed:
    acc=j['accessors'][s['output']];acc['min']=y.min(axis=0).tolist();acc['max']=y.max(axis=0).tolist();edits+=1
 jb=json.dumps(j,separators=(',',':')).encode();jb+=b' '*((-len(jb))%4);p.write_bytes(struct.pack('<4sII',b'glTF',2,28+len(jb)+len(data))+struct.pack('<I4s',len(jb),b'JSON')+jb+struct.pack('<I4s',len(data),b'BIN\0')+data);print(p.name,edits,'tracks adjusted')
