"""Add rigid articulated node pivots and reusable glTF animation clips to v0.5 meshes.
Run build.py first, then this script. No mesh duplication or external dependencies except numpy.
"""
import json,struct,math
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]/'assets/models'
def quat(axis,a):
 a=math.radians(a)/2;return [*(np.asarray(axis)*math.sin(a)),math.cos(a)]
def build(path,held):
 b=path.read_bytes();n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);data=bytearray(b[28+n:]);data=data[:j['buffers'][0]['byteLength']];nodes=j['nodes']; names={x['name']:i for i,x in enumerate(nodes)}
 if 'RigRoot' in names: raise ValueError('Already animated; rebuild static model first')
 def group(name,p,children,parent=0,parentp=(0,0,0)):
  ids=[names[x] for x in children];idx=len(nodes);names[name]=idx
  nodes.append({'name':name,'translation':(np.array(p)-parentp).tolist(),'children':ids})
  for i in ids:
   nodes[0]['children'].remove(i);nodes[i]['translation']=(-np.array(p)).tolist()
  nodes[parent]['children'].append(idx);return idx
 root=group('RigRoot',(0,0,0),list(names)[1:]); # move original nodes under root
 def pivot(name,p,children,parent=root,parentp=(0,0,0)):
  ids=[names[x] for x in children];idx=len(nodes);names[name]=idx
  nodes.append({'name':name,'translation':(np.array(p)-parentp).tolist(),'children':ids})
  for i in ids:
   nodes[root]['children'].remove(i);nodes[i]['translation']=(-np.array(p)).tolist()
  nodes[parent]['children'].append(idx);return idx
 pivot('SproutRig',(0,.218,0),['Stem','LeafL','LeafR','LeafVein-1','LeafVein1'])
 for s in (-1,1):
  pivot('EyeRig'+str(s),(s*.042,.169,.071),['Eye'+str(s),'Pupil'+str(s),'Lid'+str(s)])
  pivot('CheekRig'+str(s),(s*.067,.143,.06),['Cheek'+str(s)])
  pivot('ArmRig'+str(s),(s*.083,.105,.025),['Sleeve'+str(s),'Cuff'+str(s),'Hand'+str(s)])
  pivot('FootRig'+str(s),(s*.055,.014,.039),['Foot'+str(s),'Toe'+str(s)+'_-1','Toe'+str(s)+'_1'])
 pivot('MouthRig',(0,.132,.085),['Mouth'])
 if held:pivot('CupRig',(-.004,.052,.135),['Mug_body','Mug_handle'])
 def acc(a):
  a=np.asarray(a,dtype='<f4');pad=(-len(data))%4;data.extend(b'\0'*pad);o=len(data);data.extend(a.tobytes());v=len(j['bufferViews']);j['bufferViews'].append({'buffer':0,'byteOffset':o,'byteLength':a.nbytes});k=len(j['accessors']);j['accessors'].append({'bufferView':v,'componentType':5126,'count':len(a),'type':{1:'SCALAR',3:'VEC3',4:'VEC4'}[1 if a.ndim==1 else a.shape[1]],'min':np.atleast_1d(a.min(axis=0)).tolist(),'max':np.atleast_1d(a.max(axis=0)).tolist()});return k
 j['animations']=[]
 def clip(name,tracks):
  a={'name':name,'samplers':[],'channels':[]}
  for node,prop,times,values in tracks:
   idx=names[node];k=len(a['samplers']);a['samplers'].append({'input':acc(times),'output':acc(values),'interpolation':'LINEAR'});a['channels'].append({'sampler':k,'target':{'node':idx,'path':prop}})
  j['animations'].append(a)
 def rot(n,t,angles,axis=(0,0,1)):return (n,'rotation',t,[quat(axis,a) for a in angles])
 def scale(n,t,v):return(n,'scale',t,v)
 def move(n,t,delta):return(n,'translation',t,[np.array(nodes[names[n]].get('translation',[0,0,0]))+d for d in delta])
 def eyes(t,values):return [scale('EyeRig'+str(s),t,[[1,v,1] for v in values]) for s in (-1,1)]
 clip('Idle',[scale('RigRoot',[0,1.5,3],[[1,1,1],[1.012,1.018,1.012],[1,1,1]]),rot('SproutRig',[0,.75,1.5,2.25,3],[0,5,0,-5,0]),*eyes([0,2.45,2.55,2.68,3],[1,1,.06,1,1])])
 clip('Blink',eyes([0,.1,.23],[1,.04,1]))
 clip('Appear',[scale('RigRoot',[0,.45,.65,.85],[[.05,.05,.05],[1.06,1.06,1.06],[.98,.98,.98],[1,1,1]])])
 # Expression clips hold final pose. Approximate stylized expressions, not sculpted morphs.
 for name,l,r,ang,mouth,cheek in [('Basic',1,1,0,1,1),('Sharp',.65,.65,13,.7,1),('Idea',1.75,1.75,-5,1.8,1),('Satisfied',.22,.22,-5,.65,1),('Troubled',.75,1.15,-13,1.15,1),('Shy',.08,.08,0,.65,1.3)]:
  tr=[]
  for s,v in [(-1,l),(1,r)]:tr.extend([scale('EyeRig'+str(s),[0,.3],[[1,1,1],[1,v,1]]),rot('EyeRig'+str(s),[0,.3],[0,-s*ang]),scale('CheekRig'+str(s),[0,.3],[[1,1,1],[cheek,cheek,1]])])
  tr.append(scale('MouthRig',[0,.3],[[1,1,1],[1,mouth,1]]));clip(name,tr)
 clip('Talk',[scale('MouthRig',[0,.15,.3,.45,.6,.75,.9,1.05,1.2],[[1,v,1] for v in [1,2.4,1,1.8,1,2.5,1,1.8,1]])])
 clip('Think',[rot('RigRoot',[0,.5,1.7,2.3],[0,-8,-8,0]),rot('SproutRig',[0,.5,1.7,2.3],[0,12,12,0])])
 clip('Dance',[rot('RigRoot',[0,.4,.8,1.2,1.6,2,2.4,2.8,3.2],[0,-13,13,-13,13,-13,13,-10,0]),move('RigRoot',[0,.4,.8,1.2,1.6,2,2.4,2.8,3.2],[[0,v,0] for v in [0,.025,0,.025,0,.025,0,.025,0]]),rot('SproutRig',[0,.4,.8,1.2,1.6,2,2.4,2.8,3.2],[0,12,-12,12,-12,12,-12,8,0])])
 # Roll around Z; move root up so side of body remains above floor (approximate).
 clip('LieDown',[rot('RigRoot',[0,.4,1.2],[0,15,90]),move('RigRoot',[0,.4,1.2],[[0,0,0],[0,.035,0],[0,.125,0]])])
 clip('GetUp',[rot('RigRoot',[0,.8,1.2],[90,15,0]),move('RigRoot',[0,.8,1.2],[[0,.125,0],[0,.035,0],[0,0,0]])])
 if held:
  ts=[0,.65,1.1,1.65,2.35,2.8]; ds=[[0,0,0],[0,.034,-.012],[0,.038,-.017],[0,.038,-.017],[0,.012,-.004],[0,0,0]]
  clip('Drink',[move('CupRig',ts,ds),*[move('ArmRig'+str(s),ts,ds) for s in (-1,1)],rot('CupRig',ts,[0,-12,-22,-22,-6,0],(1,0,0)),*eyes(ts,[1,.5,.08,.08,.7,1])])
 j['buffers'][0]['byteLength']=len(data);jb=json.dumps(j,separators=(',',':')).encode();jb+=b' '*((-len(jb))%4);data.extend(b'\0'*((-len(data))%4));path.write_bytes(struct.pack('<4sII',b'glTF',2,28+len(jb)+len(data))+struct.pack('<I4s',len(jb),b'JSON')+jb+struct.pack('<I4s',len(data),b'BIN\0')+data)
 print(path.name,len(j['animations']),path.stat().st_size)
if __name__=='__main__':
 for n in ['mogusaku','mogusaku_mug']:build(ROOT/(n+'.glb'),n.endswith('_mug'))
