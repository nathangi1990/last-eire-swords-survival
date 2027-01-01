import re
def target_key(name):
 return re.sub(r'(?:_\d+)+$','',name.split(':')[-1])
def candidate_names(source, valve=False):
 core={'pelvis':'Hips','spine_01':'Spine','spine_02':'Spine1','spine_03':'Spine2','neck_01':'Neck','Head':'Head'}
 if valve:core.update(pelvis='Pelvis',spine_03='Spine4',neck_01='Neck1',Head='Head1')
 if source in core:return [('ValveBiped.Bip01_' if valve else '')+core[source]]
 m=re.fullmatch(r'(clavicle|upperarm|lowerarm|hand|thigh|calf|foot|ball)_([lr])',source)
 if m:
  part,side=m.groups()
  names={'clavicle':'Shoulder','upperarm':'Arm','lowerarm':'ForeArm','hand':'Hand','thigh':'UpLeg','calf':'Leg','foot':'Foot','ball':'ToeBase'}
  if valve:
   names.update(clavicle='Clavicle',upperarm='UpperArm',lowerarm='Forearm',thigh='Thigh',calf='Calf',ball='Toe0')
   return ['ValveBiped.Bip01_'+side.upper()+'_'+names[part]]
  return [('Left' if side=='l' else 'Right')+names[part]]
 m=re.fullmatch(r'(thumb|index|middle|ring|pinky)_0([123])_([lr])',source)
 if m:
  finger,num,side=m.groups()
  if valve:
   n=str(['thumb','index','middle','ring','pinky'].index(finger))
   return ['ValveBiped.Bip01_'+side.upper()+'_Finger'+n+('' if num=='1' else str(int(num)-1))]
  return [('Left' if side=='l' else 'Right')+'Hand'+finger.title()+num]
 return []
def mapping(source,target):
 valve=any('ValveBiped.Bip01_' in j['name'] for j in target)
 result=[]
 for j in source:
  names=candidate_names(j['name'],valve)
  matches=[t for t in target if target_key(t['name']) in names]
  if len(matches)==1:result.append({'source':j['index'],'target':matches[0]['index'],'sourceName':j['name'],'targetName':matches[0]['name']})
 return result
