import json, os
from PIL import Image, ImageDraw
R='src/main/resources'; A=f'{R}/assets/aurablade'; D=f'{R}/data/aurablade'
def put(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(obj, open(path,'w'), indent=1)

lang={"itemGroup.aurablade":"Aurablade","item.aurablade.knight_longsword":"Knight Longsword",
 "item.aurablade.greatsword":"Greatsword","item.aurablade.curved_blade":"Curved Blade",
 "item.aurablade.spell_tome":"Spell Tome","item.aurablade.spell_tome.named":"%s Tome, Vol. %s",
 "key.categories.aurablade":"Aurablade","key.aurablade.menu":"Character Menu","key.aurablade.technique":"Use Technique",
 "key.aurablade.next_technique":"Next Technique","key.aurablade.cast":"Cast Spell","key.aurablade.next_spell":"Next Spell",
 "key.aurablade.aura":"Toggle Battle Aura",
 "msg.aurablade.already_read":"You have already studied this.","msg.aurablade.too_advanced":"Too advanced. Read Vol. %s first.",
 "msg.aurablade.studied":"Knowledge gained: %s","msg.aurablade.no_aura":"Battle Aura not awakened.",
 "msg.aurablade.no_tech":"No technique equipped.","msg.aurablade.need_sword":"You need a sword.",
 "msg.aurablade.cooldown":"Ready in %ss","msg.aurablade.no_target":"No target.","msg.aurablade.no_spell":"No spell selected.",
 "msg.aurablade.no_mana":"Not enough mana.","msg.aurablade.point":"+1 Skill Point",
 "msg.aurablade.rank_up":"%s rank achieved: %s",
 "style.aurablade.sword_god":"Sword God","style.aurablade.water_god":"Water God","style.aurablade.north_god":"North God"}
for i,n in enumerate(["Unranked","Elementary","Intermediate","Advanced","Saint","King","Emperor","God"]): lang[f"rank.aurablade.{i}"]=n
for s in ["fire","water","earth","wind","healing"]: lang[f"school.aurablade.{s}"]=s.title()
TECH={"light_blade":"Longsword of Light","sonic_cleave":"Sonic Cleave","flow":"Flow Counter","domain":"Still Water Domain","shadow_step":"Shadow Step","thrown_blade":"Thrown Blade"}
for k,v in TECH.items(): lang[f"tech.aurablade.{k}"]=v

# ---- skill tree ----
def node(out,id,name,desc,x,y,parents,fx,cost=1,rank=0,style="any"):
    out.append(dict(id=id,name=name,desc=desc,x=x,y=y,parents=parents,effects=fx,cost=cost,rank=rank,style=style))
core=[]; node(core,"core","Awakened Path","The root of every discipline.",0,0,[],{"health":2},cost=1)
put(f'{D}/aurablade_defs/core.json',{"nodes":core})

def technique(out,style,tech,x,y,parent,rank,mods):
    """Unlock node plus one column per modifier, each with three tiers."""
    node(out,tech,TECH[tech],f"Unlocks {TECH[tech]}.",x,y,[parent],{f"{tech}.unlock":1},cost=2,rank=rank,style=style)
    for i,(key,name,desc,val) in enumerate(mods):
        cx=x+int((i-(len(mods)-1)/2)*34); prev=tech
        for tier in range(1,4):
            nid=f"{tech}_{key}{tier}"
            node(out,nid,f"{name} {'I'*tier}",f"{TECH[tech]}: {desc}",cx,y+40*tier,[prev],{f"{tech}.{key}":val},
                 cost=tier,rank=min(7,rank+tier-1),style=style)
            prev=nid

DMG=("damage","Keen Edge","+15% damage.",0.15); CD=("cooldown","Swift Draw","-10% cooldown.",0.10)
styles={
 "sword_god":(-1100,[("light_blade",1,[DMG,("range","Far Flash","+2 dash distance.",2),CD,("echo","Afterimage","+1 follow-up hit.",1),("stun","Blinding Light","Longer stagger.",15),("lifesteal","Radiant Siphon","+1 heart piece healed per target.",1)]),
                     ("sonic_cleave",2,[DMG,("range","Long Wind","+4 range.",4),("radius","Wide Arc","Wider slash.",0.6),CD,("echo","Twin Cleave","+1 follow-up hit.",1)])]),
 "water_god":(-600,[("flow",1,[("duration","Calm Mind","+0.25s parry window.",5),("counter","Riposte","+40% counter damage.",0.4),CD,("radius","Ripple","Counter hits nearby foes.",1.5),("heal","Tranquility","Heal on parry.",2)]),
                    ("domain",3,[DMG,("radius","Wide Waters","+1 radius.",1),CD,("stun","Undertow","Longer slow.",20)])]),
 "north_god":(-120,[("shadow_step",1,[DMG,("range","Long Shadow","+3 range.",3),CD,("bleed","Venom","Longer bleed.",1),("duration","Vanish","Invisible after striking.",30)]),
                    ("thrown_blade",2,[DMG,("range","Strong Arm","+4 range.",4),CD,("echo","Hidden Knives","+1 follow-up hit.",1),("bleed","Serrated","Longer bleed.",1)])])}
for style,(x,techs) in styles.items():
    out=[]; nm=lang[f"style.aurablade.{style}"]
    node(out,style,f"{nm} Initiate",f"+5% damage while using {nm}.",x,60,["core"],{f"{style}.damage":0.05},style=style)
    prev=style
    for i in range(2,8):
        nid=f"{style}_form{i}"
        node(out,nid,f"{nm} Form {i}",f"+5% damage while using {nm}.",x,60+45*(i-1),[prev],{f"{style}.damage":0.05},cost=1+i//3,rank=i-1,style=style)
        prev=nid
    technique(out,style,techs[0][0],x-130,120,style,techs[0][1],techs[0][2])
    technique(out,style,techs[1][0],x+130,120 if style!="sword_god" else 130,style,techs[1][1],techs[1][2])
    put(f'{D}/aurablade_defs/{style}.json',{"nodes":out})

def chain(out,prefix,name,desc,x,y,parent,key,val,n=5,style="any",rank=0):
    prev=parent
    for i in range(1,n+1):
        nid=f"{prefix}{i}"
        node(out,nid,f"{name} {['I','II','III','IV','V'][i-1]}",desc,x,y+42*(i-1),[prev],{key:val},cost=1+(i-1)//2,rank=rank,style=style)
        prev=nid

body=[]; node(body,"body","Body Training","Gateway to physical passives.",300,60,["core"],{"health":1})
for i,(p,nm,desc,k,v) in enumerate([("vit","Vitality","+2 max health.","health",2),("str","Strength","+4% sword damage.","melee.damage",0.04),
  ("skin","Iron Skin","+1 armor.","armor",1),("foot","Footwork","+3% move speed.","speed",0.03),("hand","Quick Hands","+4% attack speed.","attack_speed",0.04),
  ("crit","Precision","+4% crit chance.","crit.chance",0.04),("brut","Brutality","+10% crit damage.","crit.damage",0.10),
  ("guard","Endurance","-3% damage taken.","damage_reduction",0.03),("leech","Vampirism","+1% lifesteal.","lifesteal",0.01),("wis","Battle Sense","+10% skill XP.","xp.bonus",0.10)]):
    chain(body,p,nm,desc,160+i*32,110,"body",k,v)
put(f'{D}/aurablade_defs/body.json',{"nodes":body})

aura=[]; node(aura,"touki","Battle Aura","Awaken Touki. Needs Advanced rank in any style.",620,60,["core"],{"touki.unlock":1},cost=5,rank=3)
for i,(p,nm,desc,k,v) in enumerate([("apool","Deep Reserve","+25 aura.","aura.max",25),("areg","Circulation","+0.3 aura regen.","aura.regen",0.3),
  ("aeff","Restraint","-10% aura drain.","aura.drain",0.10),("adm","Burning Aura","+8% damage with aura.","aura.damage",0.08),("adef","Aura Mantle","-5% damage taken with aura.","aura.armor",0.05)]):
    chain(aura,p,nm,desc,560+i*32,110,"touki",k,v,rank=3)
put(f'{D}/aurablade_defs/aura.json',{"nodes":aura})

magic=[]; node(magic,"arcane","Arcane Study","Gateway to magic passives.",920,60,["core"],{"mana.max":20})
for i,(p,nm,desc,k,v) in enumerate([("mpool","Mana Vessel","+30 mana.","mana.max",30),("mreg","Meditation","+0.5 mana regen.","mana.regen",0.5),
  ("mpow","Amplify","+6% spell power.","spell.power",0.06),("mcost","Silent Casting","-6% mana cost.","spell.cost",0.06),("mcd","Quick Chant","-6% spell cooldown.","spell.cooldown",0.06)]+
  [(f"m{s}",f"{s.title()} Affinity",f"+10% {s} spell power.",f"spell.{s}.power",0.10) for s in ["fire","water","earth","wind","healing"]]):
    chain(magic,p,nm,desc,775+i*32,110,"arcane",k,v)
put(f'{D}/aurablade_defs/magic.json',{"nodes":magic})

# ---- rank tasks ----
def T(t,c,l): return {"target":t,"count":c,"label":l}
put(f'{D}/aurablade_defs/ranks.json',{"tasks":{
 "sword_god":[T("minecraft:zombie",15,"Slay zombies"),T("minecraft:skeleton",20,"Slay skeletons"),T("#minecraft:raiders",15,"Cut down raiders"),T("minecraft:blaze",15,"Slay blazes"),T("minecraft:wither_skeleton",30,"Slay wither skeletons"),T("minecraft:wither",1,"Defeat the Wither"),T("minecraft:warden",1,"Defeat the Warden")],
 "water_god":[T("minecraft:spider",15,"Slay spiders"),T("minecraft:drowned",20,"Slay drowned"),T("minecraft:guardian",15,"Slay guardians"),T("minecraft:elder_guardian",1,"Defeat an elder guardian"),T("minecraft:enderman",40,"Slay endermen"),T("minecraft:elder_guardian",3,"Defeat elder guardians"),T("minecraft:ender_dragon",1,"Defeat the Ender Dragon")],
 "north_god":[T("hostile",25,"Defeat any monsters"),T("minecraft:creeper",20,"Slay creepers"),T("minecraft:witch",10,"Slay witches"),T("minecraft:phantom",20,"Slay phantoms"),T("minecraft:piglin_brute",10,"Slay piglin brutes"),T("minecraft:ravager",5,"Slay ravagers"),T("minecraft:warden",1,"Defeat the Warden")]}})

# ---- spells ----
spells=[]
table={"fire":[("fireball","Fireball","bolt"),("flame_pillar","Flame Pillar","burst"),("fire_wave","Fire Wave","push"),("inferno","Exploding Inferno","burst")],
 "water":[("water_ball","Water Ball","bolt"),("ice_lance","Ice Lance","bolt"),("frost_nova","Frost Nova","push"),("cumulonimbus","Cumulonimbus","burst")],
 "earth":[("stone_bullet","Stone Bullet","bolt"),("earth_wall","Earth Armor","shield"),("quake","Quake","push"),("rock_cannon","Rock Cannon","bolt")],
 "wind":[("air_blade","Wind Blade","bolt"),("gust","Gust","push"),("tempest","Tempest","burst"),("sky_cutter","Sky Cutter","bolt")],
 "healing":[("heal","Healing","heal"),("barrier","Barrier","shield"),("x_heal","Greater Healing","heal"),("god_heal","Saint Healing","heal")]}
for school,lst in table.items():
    for i,(id,name,typ) in enumerate(lst):
        base={"bolt":7,"burst":8,"push":4,"heal":6,"shield":8}[typ]
        spells.append(dict(id=id,name=name,school=school,type=typ,knowledge=100*(i+1),mana=15+15*i,power=base*(1+0.6*i),cooldown=20+30*i))
        lang[f"spell.aurablade.{id}"]=name
put(f'{D}/aurablade_defs/spells.json',{"spells":spells})

# ---- recipes (vol 1 and 2) ----
for s,item in {"fire":"blaze_powder","water":"prismarine_shard","earth":"clay_ball","wind":"feather","healing":"glistering_melon_slice"}.items():
    for vol,extra in ((1,"lapis_lazuli"),(2,"gold_ingot")):
        put(f'{D}/recipes/tome_{s}_{vol}.json',{"type":"minecraft:crafting_shaped","pattern":[" I ","EBE"," I "],
          "key":{"I":{"item":f"minecraft:{item}"},"E":{"item":f"minecraft:{extra}"},"B":{"item":"minecraft:book"}},
          "result":{"item":"aurablade:spell_tome","nbt":{"School":s,"Volume":vol}}})
for name,pat,key in [("knight_longsword",[" I"," I ","S "],None),("greatsword",[" DD","IDD","SI "],None),("curved_blade",["  I"," I ","SL "],None)]:
    pass
K=lambda **kw:{k:{"item":"minecraft:"+v} for k,v in kw.items()}
for name,pat,key in [("knight_longsword",["  I","BI ","SB "],K(I="iron_ingot",B="iron_nugget",S="stick")),
                     ("greatsword",[" DD","IDD","SI "],K(D="diamond",I="iron_ingot",S="stick")),
                     ("curved_blade",[" II"," I ","S  "],K(I="iron_ingot",S="stick"))]:
    put(f'{D}/recipes/{name}.json',{"type":"minecraft:crafting_shaped","pattern":pat,"key":key,"result":{"item":f"aurablade:{name}"}})

# ---- tags + Epic Fight movesets ----
own=["knight_longsword","greatsword","curved_blade"]
ef=[{"id":f"epicfight:{m}_{t}","required":False} for m in ["wooden","stone","iron","golden","diamond","netherite"] for t in ["greatsword","longsword","dagger","spear","tachi"]]
ef+=[{"id":"epicfight:uchigatana","required":False}]
put(f'{D}/tags/items/style_weapons.json',{"values":[f"aurablade:{n}" for n in own]+ef})
put(f'{R}/data/minecraft/tags/items/swords.json',{"replace":False,"values":[f"aurablade:{n}" for n in own]})
for n,t in zip(own,["longsword","greatsword","uchigatana"]):
    put(f'{D}/capabilities/weapons/{n}.json',{"type":f"epicfight:{t}"})

# ---- models + original textures ----
os.makedirs(f'{A}/textures/item',exist_ok=True)
def sword(name,w,curve,blade):
    im=Image.new('RGBA',(16,16)); d=ImageDraw.Draw(im)
    pts=[(5,10),(9,6-curve),(14,1)]
    d.line(pts,fill=(40,40,50,255),width=w+2); d.line(pts,fill=blade,width=w)
    d.line([(3,8),(7,12)],fill=(196,150,60,255),width=2); d.line([(4,11),(2,13)],fill=(90,55,30,255),width=2)
    d.point((1,14),fill=(232,200,121,255)); im.save(f'{A}/textures/item/{name}.png')
sword("knight_longsword",2,0,(210,216,228,255)); sword("greatsword",4,0,(130,220,215,255)); sword("curved_blade",2,1,(225,225,235,255))
im=Image.new('RGBA',(16,16)); d=ImageDraw.Draw(im)
d.rectangle([3,1,12,14],fill=(90,45,30,255),outline=(40,20,12,255)); d.rectangle([11,2,12,13],fill=(235,220,190,255))
d.ellipse([5,5,9,9],fill=(232,200,121,255)); im.save(f'{A}/textures/item/spell_tome.png')
for n in own+["spell_tome"]:
    put(f'{A}/models/item/{n}.json',{"parent":"minecraft:item/{}".format("handheld" if n!="spell_tome" else "generated"),"textures":{"layer0":f"aurablade:item/{n}"}})
put(f'{A}/lang/en_us.json',lang)

# ---- validate tree ----
nodes=[]
import glob
for f in glob.glob(f'{D}/aurablade_defs/*.json'): nodes+=json.load(open(f)).get("nodes",[])
ids=[n["id"] for n in nodes]
assert len(ids)==len(set(ids)) and all(p in ids for n in nodes for p in n["parents"])
pts=[(n["x"],n["y"],n["id"]) for n in nodes]
over=[(a[2],b[2]) for i,a in enumerate(pts) for b in pts[i+1:] if abs(a[0]-b[0])<24 and abs(a[1]-b[1])<24]
print("nodes",len(nodes),"overlaps",len(over),over[:8])
print("size", len(json.dumps({f:json.load(open(f)) for f in glob.glob(f'{D}/aurablade_defs/*.json')})))
