import os, unreal as u
E=u.EditorAssetLibrary
M=u.MaterialEditingLibrary
T=u.AssetToolsHelpers.get_asset_tools()
base=os.path.abspath(os.path.join(u.Paths.project_dir(),'Tools','Art'))
folder='/Game/Coast'
if not E.does_directory_exist(folder): E.make_directory(folder)
def imported(name):
    asset=folder+'/'+name.split('.')[0]
    if not E.does_asset_exist(asset):
        t=u.AssetImportTask()
        t.filename=os.path.join(base,name)
        t.destination_path=folder
        t.automated=True
        t.save=True
        T.import_asset_tasks([t])
    obj=E.load_asset(asset)
    assert obj, name
    if '_nor_' in name:
        obj.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_NORMALMAP)
        obj.set_editor_property('srgb',False)
        E.save_loaded_asset(obj)
    print('Imported',name,obj.get_class().get_name())
    return obj
tex={}
for k,n in [('Aerial','aerial_grass_rock'),('Sand','coast_sand_05'),('Grass','sparse_grass'),('Rock','rock_face_03'),('Road','asphalt_02'),('Dust','gravel_road'),('Wear','rough_plaster_03'),('Bark','pine_bark')]:
    tex[k]=imported(n+'_diff_1k.jpg')
    tex[k+'N']=imported(n+'_nor_dx_1k.jpg')
imported('sky.hdr')
tex['SkyMap']=imported('dusk.hdr')
print('SHADERS',dir(u.CustomMaterialOutputType))
def shader(name, streams, outputs, code, lit=True, blend=None, double=True, instance=False):
    if os.getenv('ONLY') and name not in os.getenv('ONLY').split(','):return
    key=folder+'/'+name
    m=E.load_asset(key) if E.does_asset_exist(key) else T.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
    M.delete_all_material_expressions(m)
    m.set_editor_property('two_sided',double)
    if not lit: m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    if blend: m.set_editor_property('blend_mode',getattr(u.BlendMode,'BLEND_'+blend))
    if instance: m.set_editor_property('used_with_instanced_static_meshes',True)
    H=u.CustomMaterialOutputType
    p=M.create_material_expression(m,u.MaterialExpressionCustom,-450,0)
    p.set_editor_property('code',code)
    p.set_editor_property('description',name)
    p.set_editor_property('output_type',H.CMOT_FLOAT3)
    inp=[]; out=[]
    for field in streams.split():
        entry=u.CustomInput()
        entry.set_editor_property('input_name',field)
        inp.append(entry)
    for field in outputs.split()[1:]:
        entry=u.CustomOutput()
        entry.set_editor_property('output_name','BW'+field)
        entry.set_editor_property('output_type',H.CMOT_FLOAT3 if field in ('NORMAL','EMISSIVE_COLOR','BASE_COLOR') else H.CMOT_FLOAT1)
        out.append(entry)
    p.set_editor_property('inputs',inp)
    p.set_editor_property('additional_outputs',out)
    for i,field in enumerate(streams.split()):
        n={'Col':'VertexColor','MaskA':'VertexColor','Pos':'WorldPosition','Dir':'CameraVectorWS','Clock':'Time','Coord':'TextureCoordinate','Eye':'CameraPositionWS','Flip':'TwoSidedSign'}.get(field,'TextureObject')
        node=M.create_material_expression(m,getattr(u,'MaterialExpression'+n),-920,-240+i*190)
        if field in tex:
            node.set_editor_property('texture',tex[field])
            enum=u.MaterialSamplerType
            if field.endswith('N'): node.set_editor_property('sampler_type',enum.SAMPLERTYPE_NORMAL)
            elif field=='SkyMap': node.set_editor_property('sampler_type',enum.SAMPLERTYPE_LINEAR_COLOR)
        ok=M.connect_material_expressions(node,'A' if field=='MaskA' else '',p,field)
        assert ok, ('input',name,field)
    for i,field in enumerate(outputs.split()):
        ok=M.connect_material_property(p,('BW'+field if i else ''),getattr(u.MaterialProperty,'MP_'+field))
        assert ok, ('output',name,field)
    if name=='Foliage':
        w=M.create_material_expression(m,u.MaterialExpressionCustom,-350,780)
        w.set_editor_property('code', """float sway=sin(Clock*1.7 + Pos.x*.007+Pos.y*.003)+.31*sin(Clock*4.6+Pos.y*.039);
return float3(sway*4.1,sway*2.7,sway*.6)*saturate(1.-frac(Coord.y*2.));""")
        w.set_editor_property('output_type',H.CMOT_FLOAT3)
        params=[]
        for field in ('Pos','Clock','Coord'):
            arg=u.CustomInput()
            arg.set_editor_property('input_name',field)
            params.append(arg)
        w.set_editor_property('inputs',params)
        for i,n in enumerate(('WorldPosition','Time','TextureCoordinate')):
            node=M.create_material_expression(m,getattr(u,'MaterialExpression'+n),-880,780+185*i)
            assert M.connect_material_expressions(node,'',w,('Pos','Clock','Coord')[i])
        assert M.connect_material_property(w,'',u.MaterialProperty.MP_WORLD_POSITION_OFFSET)
    # Renderer compiles on load
    E.save_loaded_asset(m,False)
    print('SHADER READY',name)
shader('Alloy','Col MaskA Pos Wear WearN','BASE_COLOR METALLIC ROUGHNESS EMISSIVE_COLOR NORMAL','''
float2 st=(Pos.xy + Pos.z * float2(0.61,0.82))*.015;
float3 patina=Texture2DSample(Wear,WearSampler,st).rgb;
float mark=clamp(dot(patina,float3(.6,.9,.4)),.32,1.4);
float a=MaskA;
float3 c=pow(max(float3(0,0,0),Col.rgb),2.18);
BWMETALLIC=step(.02,a)*(1.-smoothstep(.48,.84,a))*.74;
BWROUGHNESS=clamp(0.07+a*.78+patina.r*.23,.16,.99);
BWEMISSIVE_COLOR=c*(a<.015?5.8:.022);
float2 grain=(Texture2DSample(WearN,WearNSampler,st).xy*2.-1.);
BWNORMAL=normalize(float3(grain*.23,1));
float3 old=Texture2DSample(Wear,WearSampler,st*.271).rgb;
float3 patinated=c*(.74+.28*mark+old*.19);
patinated*=lerp(.82,1.,smoothstep(.08,.38,patina.r));
return patinated;
''',instance=True)
shader('Cloudbank','Dir SkyMap','EMISSIVE_COLOR','''
float3 d=-Dir;
float3 v=normalize(float3(d.x,d.y,max(.014,d.z*.71+.014)));
float3 sky=TextureCubeSample(SkyMap,SkyMapSampler,v).rgb;
float hz=1.-smoothstep(-.028,.051,d.z);
sky=lerp(min(sky*float3(.55,.59,.64),9.),float3(.51,.61,.697),hz);
return sky;
''',False)
shader('Caldera','Col MaskA Pos Eye Aerial Sand Grass Rock Road Dust RockN GrassN','BASE_COLOR NORMAL ROUGHNESS','''
float2 p=Pos.xy;
float2 uv=p/617.;
float3 macro=Texture2DSample(Aerial,AerialSampler,p/6400).rgb;
float3 contrast=Texture2DSample(Dust,DustSampler,p/3600).rgb;
float3 cliff=Texture2DSample(Rock,RockSampler,(p+Pos.z*float2(.6,.43))/980).rgb;
float3 sand=Texture2DSample(Sand,SandSampler,uv*1.3).rgb;
float3 lawn=Texture2DSample(Grass,GrassSampler,uv).rgb;
float3 track=Texture2DSample(Road,RoadSampler,p/520.).rgb;
float dist=length(Pos-Eye);
float k=smoothstep(840,13000,dist);
float3 green=lerp(lawn*float3(.61,.97,.52),macro*float3(.59,1.01,.50),.15+.62*k);
float3 g2=Texture2DSample(Grass,GrassSampler,p*.000643+float2(macro.r,cliff.g)*.03).rgb;
green*=.47+contrast*1.42+g2*.73;
float mixRock=saturate(Col.g*1.25+(cliff.r-.28)*.43);
float3 soil=lerp(green,cliff*float3(.77,.82,.86),mixRock);
soil=lerp(soil,sand*float3(1.,.92,.82),Col.r);
soil=lerp(soil,lerp(contrast*float3(.68,.77,.83),track*.85,smoothstep(.72,.93,Col.b)),saturate(Col.b*1.7));
float2 gnorm=Texture2DSample(GrassN,GrassNSampler,uv).xy*2.-1.;
float2 rnorm=Texture2DSample(RockN,RockNSampler,(p+Pos.z*float2(.6,.43))/980).xy*2.-1.;
BWNORMAL=normalize(float3(lerp(gnorm,rnorm,mixRock)*(.97-.48*k)*(1.-Col.b*.8),1.));
BWROUGHNESS=lerp(.38,.89,smoothstep(-10,95,Pos.z));
return soil*lerp(.35,1.,smoothstep(0,100,Pos.z))*MaskA*1.14;
''',double=False)
shader('Surf','Pos Eye Dir Coord Clock GrassN Sand RockN SkyMap','BASE_COLOR NORMAL ROUGHNESS EMISSIVE_COLOR','''
float2 p=Pos.xy;
float2 wind=float2(.037,.022)*Clock;
float2 a=Texture2DSample(GrassN,GrassNSampler,p/float2(1430,1780)+wind).xy*2.-1.;
float2 b=Texture2DSample(RockN,RockNSampler,p.yx/float2(5500,7230)-wind*.6).yx*2.-1.;
float2 ss=Texture2DSample(RockN,RockNSampler,p/float2(845,460)-wind).xy*2.-1.;
float depth=max(0.,Coord.x);
float s=saturate(depth*.0014);
float near=1.-smoothstep(1000,13000,distance(Pos,Eye));
float2 slope=a*.123+b*.28+ss*(.072+.08*near)+float2(.046,.036)*sin(p.yx*.00041+Clock*.32+2.*b);
float fr=pow(1.-saturate(Dir.z),3.);
float surfnoise=Texture2DSample(Sand,SandSampler,p/2400.-wind*.49).g;
float crest=depth*.009-Clock*1.8+surfnoise*3.+b.y;
float lather=smoothstep(.29,.83,surfnoise+.20*sin(crest)+a.y*.21);
float foam=(1.-smoothstep(8.,180.,depth))*(lather+.18)+(1.-smoothstep(0.,390.,depth))*smoothstep(.72,1.,sin(crest))*lather;
float3 sea=lerp(float3(.042,.35,.32),float3(.003,.045,.086),smoothstep(.08,.99,s));
sea=lerp(sea,float3(.002,.021,.051),smoothstep(1350,4000,depth));
sea=lerp(sea,float3(.097,.205,.28),fr*.62);
BWNORMAL=normalize(float3(slope,1.));
BWROUGHNESS=.192+.075*near+saturate(foam)*.55;
float3 reflected=reflect(-Dir,normalize(float3(slope,1.)));
float3 sky=TextureCubeSample(SkyMap,SkyMapSampler,float3(reflected.xy,abs(reflected.z)*.65+.015)).rgb;
BWEMISSIVE_COLOR=sea*float3(.17,.32,.4)+min(sky,.93)*(.014+.131*fr)*(1.-saturate(foam));
return lerp(sea,float3(.82,.92,.89),saturate(foam));
''',double=False)
shader('Front','Pos Clock Coord Wear Dir','EMISSIVE_COLOR OPACITY','''
float x=Coord.x*55.;
float2 uv=float2(x,Pos.z/9600.-Clock*.03);
float fog=Texture2DSample(Wear,WearSampler,uv).g;
float wave=pow(.5+.5*cos((Pos.z/230.)-Clock*2.+fog*.65),20.);
float strike=pow(.5+.5*sin(x*14.+sin(Pos.z/730.)*1.3+Clock),55.);
BWOPACITY=(.12+fog*.21+wave*.18+strike*.16)*(1.-smoothstep(12000.,42000.,Pos.z));
return float3(.075,.6,1.6)*(1.+strike+wave*.7);
''',False,'ADDITIVE')
shader('Smoke','Col MaskA Coord Wear Rock Clock','EMISSIVE_COLOR OPACITY','''
float v=Texture2DSample(Wear,WearSampler,Coord*.68).g;
float f=length(Coord-.5)*2.;
float w=Texture2DSample(Rock,RockSampler,Coord*.91+float2(0,Clock*.087)).r;
BWOPACITY=pow(saturate(1.04-f*f-v*.26),1.81)*MaskA*(.62+w*1.13);
return pow(Col.rgb,2.2)*1.12;
''',False,'TRANSLUCENT')
shader('Sparks','Col MaskA Coord Rock Clock','EMISSIVE_COLOR OPACITY','''
float2 q=Coord-.5;
float w=Texture2DSample(Rock,RockSampler,Coord*.91+float2(0,Clock*.37)).r;
float f=pow(saturate(1.-dot(q,q)*4.),2.);
BWOPACITY=f*MaskA*(.23+1.5*w);
return pow(Col.rgb,2.)*8.;
''',False,'ADDITIVE')
tex['Atlas']=imported('leaflets.tga')
shader('Foliage','Coord Col Atlas Flip','BASE_COLOR OPACITY_MASK EMISSIVE_COLOR ROUGHNESS NORMAL','''
float4 pix=Texture2DSampleBias(Atlas,AtlasSampler,Coord,-1.42);
float3 c=pow(Col.rgb,4.66)*(.19+pix.r*1.4);
c*=float3(.90,.99,.96);
BWOPACITY_MASK=pix.a*.87;
BWNORMAL=normalize(float3((pix.g-.35)*.45,(.47-pix.r)*.68,Flip));
BWEMISSIVE_COLOR=c*.29;
BWROUGHNESS=.88;
return c;
''',True,'MASKED',instance=True)
shader('Instrument','Col MaskA Coord Wear WearN','BASE_COLOR METALLIC ROUGHNESS EMISSIVE_COLOR NORMAL','''
float2 st=Coord;
float3 patina=Texture2DSample(Wear,WearSampler,st).rgb;
float mark=clamp(dot(patina,float3(.6,.9,.4)),.32,1.4);
float a=MaskA;
float3 c=pow(max(float3(0,0,0),Col.rgb),2.18);
BWMETALLIC=step(.02,a)*(1.-smoothstep(.48,.84,a))*.74;
BWROUGHNESS=clamp(0.07+a*.78+patina.r*.23,.16,.99);
BWEMISSIVE_COLOR=c*(a<.015?5.8:.022);
float2 grain=(Texture2DSample(WearN,WearNSampler,st).xy*2.-1.);
BWNORMAL=normalize(float3(grain*.15,1));
return c*(.85+.22*mark);
''',instance=True)

# Direct texture sample nodes keep the instanced surface textures in the
# cooked material's texture list. Project them in world space at a fixed scale.
def surface(name, prefix, coords, tint):
    if os.getenv('ONLY') and name not in os.getenv('ONLY').split(','):return
    key=folder+'/'+name
    m=E.load_asset(key) if E.does_asset_exist(key) else T.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
    M.delete_all_material_expressions(m)
    m.set_editor_property('two_sided',True)
    m.set_editor_property('used_with_instanced_static_meshes',True)
    def expr(t,x,y):
        return M.create_material_expression(m,getattr(u,'MaterialExpression'+t),x,y)
    pos=expr('WorldPosition',-1350,0)
    uv=expr('Custom',-1090,0)
    uv.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT2)
    uv.set_editor_property('code',coords)
    inp=u.CustomInput()
    inp.set_editor_property('input_name','World')
    uv.set_editor_property('inputs',[inp])
    assert M.connect_material_expressions(pos,'',uv,'World')
    for normal in [False,True]:
        t=expr('TextureSample',-755,310 if normal else -180)
        t.set_editor_property('texture',tex[prefix+('N' if normal else '')])
        t.set_editor_property('sampler_type',u.MaterialSamplerType.SAMPLERTYPE_NORMAL if normal else u.MaterialSamplerType.SAMPLERTYPE_COLOR)
        assert M.connect_material_expressions(uv,'',t,'UVs')
        if normal:
            assert M.connect_material_property(t,'RGB',u.MaterialProperty.MP_NORMAL)
        else:
            mul=expr('Multiply',-307,-105)
            mul.set_editor_property('const_b',tint)
            assert M.connect_material_expressions(t,'RGB',mul,'A')
            assert M.connect_material_property(mul,'',u.MaterialProperty.MP_BASE_COLOR)
    r=expr('Constant',-249,203)
    r.set_editor_property('r',.83)
    assert M.connect_material_property(r,'',u.MaterialProperty.MP_ROUGHNESS)
    E.save_loaded_asset(m,False)
    print('SHADER READY',name)
surface('Cork','Bark','return float2((World.x+World.y)*.006,World.z*.0046);',.65)
surface('Clinker','Rock','return (World.xy+World.z*float2(.67,.82))/624.;',.65)

# Distort the hot core into billows, then roll it into a dark, cooling edge.
shader('Combustion','Col MaskA Coord Pos Rock Wear Grass Clock','EMISSIVE_COLOR OPACITY','''
float2 z=Coord-.5;
float2 uv=Coord*.84+float2(Pos.y*.00013,Pos.z*.00019-Clock*.58);
float2 flow=Texture2DSample(Wear,WearSampler,uv*.58).rg;
float2 d=uv+flow*.42;
float a=Texture2DSample(Rock,RockSampler,d).r;
float b=Texture2DSample(Grass,GrassSampler,d*1.76-float2(.04,Clock*.37)).g;
float c=Texture2DSample(Wear,WearSampler,d*2.7).r;
float clouds=saturate(a*.98+b*1.78+c*.59);
float h=(1.-2.*length(z))+clouds*.94-.46;
float hot=saturate((h-.19)*1.12+MaskA-.50);
BWOPACITY=saturate(h*3.4)*smoothstep(0.,.39,MaskA)*(1.-smoothstep(.42,.50,length(z)));
float3 flame=lerp(float3(.069,.033,.015),float3(4.,.268,.021),smoothstep(.08,.51,hot));
flame=lerp(flame,float3(10.,4.1,.28),smoothstep(.55,.92,hot));
return flame*lerp(float3(.49,.72,.69),float3(1.,1.,1.),Col.rgb);
''',False,'TRANSLUCENT')
