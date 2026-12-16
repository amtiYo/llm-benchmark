import unreal as u, os
base=os.path.join(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()),'Art')
assets=u.AssetToolsHelpers.get_asset_tools()
e=u.EditorAssetLibrary
m=u.MaterialEditingLibrary
def tex(name):
 path='/Game/Surface/'+name
 if not e.does_asset_exist(path):
  a=u.AssetImportTask()
  a.filename=os.path.join(base,name+('.png' if name=='branch' else '.jpg'))
  a.destination_path='/Game/Surface'
  a.automated=True
  a.save=True
  assets.import_asset_tasks([a])
 t=e.load_asset(path)
 assert t, name
 if 'sky' in name:
  t.set_editor_property('max_texture_size',4096)
  e.save_loaded_asset(t)
 return t
sky=tex('sunflowers_puresky')
earth=tex('aerial_grass_rock')
rocks=tex('rocky_terrain')
sand=tex('coast_sand_rocks_02')
grit=tex('cracked_concrete')
def node(name):
 global i
 i+=1
 return m.create_material_expression(mat,getattr(u,'MaterialExpression'+name),-900,i*150)
def start(n,lit=True,alpha=False):
 global mat,i,vc,uv,tm,eye
 i=0
 name='M_'+n
 path='/Game/'+name
 mat=e.load_asset(path) if e.does_asset_exist(path) else assets.create_asset(name,'/Game',u.Material,u.MaterialFactoryNew())
 m.delete_all_material_expressions(mat)
 mat.set_editor_property('two_sided',True)
 if not lit:mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
 if alpha:mat.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
 vc=node('VertexColor')
 uv=node('TextureCoordinate')
 tm=node('Time')
 eye=node('CameraVectorWS')
def out(prop,code,**kw):
 c=node('Custom')
 c.set_editor_property('code',code)
 c.set_editor_property('output_type',getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+('3' if prop in ['BASE_COLOR','EMISSIVE_COLOR','NORMAL'] else '1')))
 ins=[]
 for n in kw:
  a=u.CustomInput()
  a.set_editor_property('input_name',n)
  ins.append(a)
 c.set_editor_property('inputs',ins)
 for n,t in kw.items():
  if isinstance(t,u.Texture):
   src=node('TextureObject')
   src.set_editor_property('texture',t)
   pin=''
  elif isinstance(t,tuple):src,pin=t
  else: src,pin=t,''
  if not m.connect_material_expressions(src,pin,c,n):raise Exception(n+pin)
 if not m.connect_material_property(c,'',getattr(u.MaterialProperty,'MP_'+prop)):raise Exception(prop)
def save():
 m.layout_material_expressions(mat)
 # compiled on first load
 e.save_loaded_asset(mat,False)
 print('BAKED',mat)
start('Forge')
mat.set_editor_property('used_with_instanced_static_meshes',True)
out('BASE_COLOR','''
float a=Texture2DSample(Tex,TexSampler,st*.32).r;
float b=Texture2DSample(Tex,TexSampler,st*3.4).g;
float f=lerp(.55+1.6*a,.85+.55*b,saturate((1.-mask)*1.5));
return pow(tint.rgb,2.2)*clamp(f+.5*b, .52,1.46);''',Tex=grit,st=uv,tint=vc,mask=(vc,'A'))
out('ROUGHNESS','return clamp(mask*.98-.12,.17,.94);',mask=(vc,'A'))
out('METALLIC','return saturate(1.38-mask*1.52)*.64;',mask=(vc,'A'))
out('EMISSIVE_COLOR','return pow(tint.rgb,2.2)*((mask<.06)?6.:.021);',tint=vc,mask=(vc,'A'))
save()
start('Island')
out('BASE_COLOR','''
float3 grass=Texture2DSample(G,GSampler,st*.041).rgb;
float2 warp=Texture2DSample(G,GSampler,st*.035).rg;
float3 rock=Texture2DSample(R,RSampler,(st+warp*.9)*.103).rgb;
rock=rock*float3(.64,.74,.85)*(.8+warp.r*1.14);
float3 beach=Texture2DSample(S,SSampler,st*.20).rgb;
float3 detail=Texture2DSample(G,GSampler,st*.45).rgb;
float3 land=lerp(grass*float3(.67,.86,1.14),rock*1.12,saturate(k.r*1.3+detail.r-.12));
land=lerp(land,beach*1.24,k.g);
land=lerp(land,rock*float3(.42,.46,.49),k.b);
return land*(.61+detail.r*1.85)*(.4+shade*.74);''',st=uv,k=vc,shade=(vc,'A'),G=earth,R=rocks,S=sand)
out('NORMAL','''
float2 p=st*.41;
float a=Texture2DSample(G,GSampler,p).x;
float b=Texture2DSample(G,GSampler,p+float2(.002,0.)).x;
float c=Texture2DSample(G,GSampler,p+float2(0.,.002)).x;
return normalize(float3(float2(a-b,a-c)*1.7,1.));''',G=earth,st=uv)
out('ROUGHNESS','return .84;')
save()
start('Cloud',False)
out('EMISSIVE_COLOR','''
float3 s=Texture2DSample(Env,EnvSampler,st).rgb;
float a=max(dot(-cam,float3(.563,.582,.587)),0.);
return s*(1.15+1.5*s)+float3(6,4.7,3.8)*pow(a,480)+pow(a,9800)*35;''',st=uv,Env=sky,cam=eye)
save()
start('Ocean',False)
out('EMISSIVE_COLOR','''
float2 wind=Texture2DSample(R,RSampler,st*.0084-t*.001).rg;
st=st+wind*1.27;
float2 a=Texture2DSample(R,RSampler,st*float2(.088,.037)+t*.008).rg;
float2 b=Texture2DSample(R,RSampler,st.yx*float2(.16,.29)-t*.013).rg;
float2 d=Texture2DSample(R,RSampler,st*.016+float2(-t*.002,.0)).rg;
float2 slope=(a-.25)*.37+(b.gr-.24)*.29+(d-.25)*.4;
slope+=float2(sin(st.x*1.6+st.y*.77+t*1.5),cos(st.x*1.1-st.y*1.3-t))*.028;
float3 n=normalize(float3(slope,1.));
float3 v=reflect(-cam,n);
float2 rc=float2(.5+atan2(v.y,v.x)*.159155,.5-asin(max(.02,v.z))*.31831);
float3 env=Texture2DSampleLevel(Env,EnvSampler,rc,4).rgb;
float f=pow(1.-saturate(dot(cam,n)),4);
float spec=pow(max(0.,dot(v,float3(.563,.582,.587))),600.);
float3 water=lerp(float3(.005,.037,.058),float3(.012,.245,.238),k.r*k.r);
float foam=smoothstep(.86,1.16,k.g+d.r*.38+.14*sin(t+st.x*.83+st.y*.71)+a.r*.25);
return lerp(water*(.72+a.r*.82+d.g*.5),env*1.20,.07+.74*f)+float3(1,.92,.79)*spec*7.+foam*.78;''',st=uv,k=vc,t=tm,R=rocks,Env=sky,cam=eye)
save()
start('Mist',False,True)
out('EMISSIVE_COLOR','return pow(k.rgb,2.2)*(.6+(mask<.2?6.:0.));',k=vc,mask=(vc,'A'))
out('OPACITY','return mask>.97 ? (0.03+0.22*abs(sin(st.y*2.5))+.07*Texture2DSample(S,SSampler,st*.3).r) : pow(saturate(1.-length(st-.5)*2.),1.2)*min(1.,mask*4.)*(.44+Texture2DSample(S,SSampler,st*.43).r*2.65);',st=uv,mask=(vc,'A'),S=rocks)
save()
start('Flora')
atlas=tex('branch')
mat.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
mat.set_editor_property('opacity_mask_clip_value',.23)
mat.set_editor_property('used_with_instanced_static_meshes',True)
out('BASE_COLOR','return pow(k.rgb,2.2)*(st.x < -80. ? Texture2DSample(Tex,TexSampler,st).rgb : (.53+Texture2DSample(Rock,RockSampler,st*float2(2.4,.62)).rrr*2.35));',k=vc,Tex=atlas,st=uv,Rock=grit)
out('OPACITY_MASK','return st.x < -80. ? Texture2DSample(Tex,TexSampler,st).a : 1.;',Tex=atlas,st=uv)
out('ROUGHNESS','return .94;')
out('EMISSIVE_COLOR','return pow(k.rgb,2.2)*.018;',k=vc)
save()
