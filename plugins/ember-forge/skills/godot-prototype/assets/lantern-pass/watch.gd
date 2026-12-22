extends Node2D
const Arena=preload("res://loop.gd")
const COURT=preload("res://art/terrace.png")
var cast_atlas: Texture2D = preload("res://art/cast.png")
const FOX=Rect2(4,115,598,482)
const LORD=Rect2(615,8,639,596)
const FIEND=Rect2(68,652,447,590)
const GATE=Rect2(588,608,644,634)
const INK=Color("081122")
const IVORY=Color("fff2ce")
const MINT=Color("7dffef")
const GOLD=Color("fac47a")
const RED=Color("ff7357")
const PAUSE=Rect2(868,18,76,34)
const CTA=Rect2(390,401,180,39)
var sim=Arena.new()
var started=false
var preview=false
var blink=false
var enter=false
var time=0.
var moving=false
var font=SystemFont.new()
var display=SystemFont.new()
var zh=true
var cursor=Vector2(-100,-100)

func _ready():
	# Smooth distant art at the smallest window while keeping text and UI sharp.
	var art=cast_atlas.get_image()
	if not art.has_mipmaps() and art.generate_mipmaps()==OK:
		cast_atlas=ImageTexture.create_from_image(art)
	texture_filter=CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	font.font_names=PackedStringArray(["PingFang SC","Microsoft YaHei","Noto Sans CJK SC","WenQuanYi Micro Hei","Arial"])
	display.font_names=PackedStringArray(["Kaiti SC","STKaiti","KaiTi","Songti SC","SimSun","Noto Serif CJK SC"])
	display.fallbacks=[font]
	font.font_weight=550
	display.font_weight=700
	zh=font.has_char(0x706f) and not OS.get_cmdline_user_args().has("--en")
	if not zh:display.font_names=PackedStringArray(["Georgia","DejaVu Serif"])

func tr2(cn,en):
	return cn if zh else en

func ef_preview(which):
	if not OS.get_cmdline_user_args().has("--sandbox"):return false
	if which not in ["opening","warning","gate","keeper","cooldown","paused","lost","won","edge"]:return false
	preview=true
	started=which!="opening"
	time=3.
	sim.pos=Vector2(350,383)
	sim.foe=Vector2(658,371)
	if which=="gate":
		sim.state="gate"
		sim.pos=Vector2(471,424)
	elif which in ["opening","paused","lost","won"]:
		sim.pos=Vector2(205,388)
		sim.paused=which=="paused"
		if which in ["lost","won"]:sim.state=which
	else:
		if which!="warning":
			sim.state="keeper"
			sim.foe_hp=7
			sim.foe_max=17
			sim.route=0
			sim.power=2
		sim.wait=0.
		sim.step(1./60.,Vector2.ZERO,false,false,false)
		sim.cast=.26 if which!="cooldown" else .58
		sim.hp=86
		sim.pos=Vector2(237,405)
		if which=="edge":
			sim.pos=Vector2(463,444)
			sim.centers=[sim.pos,Vector2(630,444)]
			sim.dash=.84
		if which=="cooldown":
			sim.centers[0]=sim.pos
			sim.dash=1.34
			sim.arm=.29
			sim.shield=.08
			sim.spell=.14
	queue_redraw()
	return true

func modal():
	return sim.paused or sim.state in ["lost","won"]

func confirm():
	if sim.paused:sim.paused=false
	elif sim.state in ["lost","won"]:sim=Arena.new()
	started=true
	enter=false
	blink=false

func _input(e):
	if preview:return
	if e is InputEventMouseMotion:cursor=e.position
	if e is InputEventMouseButton and e.pressed and e.button_index==MOUSE_BUTTON_LEFT:
		if (not started or modal()) and CTA.has_point(e.position):confirm()
		elif started and not modal() and PAUSE.has_point(e.position):sim.paused=true
		return
	if not e is InputEventKey or not e.pressed or e.echo:return
	match e.physical_keycode:
		KEY_R:
			sim=Arena.new()
			started=false
			blink=false
			enter=false
			return
		KEY_ESCAPE,KEY_P:
			if started and sim.state not in ["lost","won"]:sim.paused=not sim.paused
			blink=false
			enter=false
			return
		KEY_ENTER,KEY_KP_ENTER:
			confirm()
			return
		KEY_SPACE:blink=true
		KEY_E:enter=true
		KEY_J,KEY_W,KEY_A,KEY_S,KEY_D,KEY_UP,KEY_DOWN,KEY_LEFT,KEY_RIGHT:pass
		_:return
	if not sim.paused:started=true

func pressed(key):
	return Input.is_physical_key_pressed(key)

func _physics_process(dt):
	if preview:return
	if not modal():time+=dt
	if started:
		var x=int(pressed(KEY_D) or pressed(KEY_RIGHT))-int(pressed(KEY_A) or pressed(KEY_LEFT))
		var y=int(pressed(KEY_S) or pressed(KEY_DOWN))-int(pressed(KEY_W) or pressed(KEY_UP))
		moving=(x!=0 or y!=0) and not modal()
		sim.step(dt,Vector2(x,y),pressed(KEY_J),blink,enter)
	blink=false
	enter=false
	queue_redraw()

func grad(box,top,bottom):
	draw_polygon(PackedVector2Array([box.position,Vector2(box.end.x,box.position.y),box.end,Vector2(box.position.x,box.end.y)]),PackedColorArray([top,top,bottom,bottom]))

func oval(p,r,c):
	var path=PackedVector2Array()
	for j in 64:path.append(p+Vector2.from_angle(j*TAU/64.)*r)
	draw_colored_polygon(path,c)

func diamond(p,s,c):
	draw_colored_polygon(PackedVector2Array([p+Vector2.UP*s,p+Vector2.RIGHT*s*.7,p+Vector2.DOWN*s,p+Vector2.LEFT*s*.7]),c)

func glow(p,r,c):
	for i in range(10,0,-1):draw_circle(p,r*i/10.,Color(c,c.a*.13),true,-1,true)

func text(message,x,y,size,c=IVORY,decor=false,cap=380):
	var face=display if decor else font
	var w=face.get_string_size(message,HORIZONTAL_ALIGNMENT_LEFT,-1,size).x
	if w>cap:
		size=maxi(9,int(size*cap/w))
		w=face.get_string_size(message,HORIZONTAL_ALIGNMENT_LEFT,-1,size).x
	var pos=Vector2(roundf(x-w*.5),y)
	draw_string_outline(face,pos,message,HORIZONTAL_ALIGNMENT_LEFT,-1,size,4,Color("07111cd8"))
	draw_string(face,pos,message,HORIZONTAL_ALIGNMENT_LEFT,-1,size,c)

func hairline(a,b,col):
	draw_polyline_colors(PackedVector2Array([a,b]),PackedColorArray([col,Color(col,0.)]),1.,true)

func frame(box,edge,fill,k=6.):
	var a=box.position
	var b=box.end
	var path=PackedVector2Array([a+Vector2(k,0),Vector2(b.x-k,a.y),Vector2(b.x,a.y+k),b-Vector2(0,k),b-Vector2(k,0),Vector2(a.x+k,b.y),Vector2(a.x,b.y-k),a+Vector2(0,k),a+Vector2(k,0)])
	draw_colored_polygon(path,fill)
	draw_polyline(path,edge,1.,true)

func horizon():
	var drift=(sim.pos.x-480)*.022
	# The distant river moves with the camera, the wet tiles stay planted.
	draw_texture_rect_region(COURT,Rect2(-11.-drift,0,982,271),Rect2(0,0,1672,472))
	draw_texture_rect_region(COURT,Rect2(0,271,960,269),Rect2(0,472,1672,469))
	grad(Rect2(0,0,960,122),Color("041226cf"),Color("0a193100"))
	grad(Rect2(0,418,960,122),Color("06112600"),Color("040b19f5"))
	for i in 43:
		var p=Vector2(fposmod(i*241.61+time*7.,1010)-22,460-fposmod(17*i+time*(6+i%7),396))
		var a=.52+.36*sin(i+time*1.4)
		if i%4==0:glow(p,7.,Color(GOLD,a*.45))
		diamond(p,1.+i%4*.46,Color(GOLD,a))
	for i in 7:
		var p=Vector2(fposmod(i*135.+time*(21+i),1010)-25,fposmod(i*69.+time*24.,466))
		draw_set_transform(p,sin(time+i)*2.,Vector2(1.,.5+.44*sin(3*time+i)))
		oval(Vector2.ZERO,Vector2(4.6,2),Color("dc5727dd"))
	draw_set_transform(Vector2.ZERO)

func sprite(region,p,h,tilt=0.,flip=1,modulate=Color.WHITE):
	var w=h*region.size.x/region.size.y
	draw_set_transform(p,tilt,Vector2(flip,1))
	draw_texture_rect_region(cast_atlas,Rect2(-w/2.,-h,w,h),region,modulate)
	draw_set_transform(Vector2.ZERO)

func shadow(p,w):
	for i in 7:oval(p,Vector2(w-i*3.,w*.216-i*.9),Color("00091b29"))

func gate(index):
	var p=Arena.GATES[index]
	var c=GOLD if index==0 else MINT
	var near=sim.distance_to_gate()==index
	shadow(p,88.)
	glow(p-Vector2(0,61),103.,Color(c,.37+.08*sin(time*3.)))
	sprite(GATE,p,161.,0.,1,Color("ffd893") if index==0 else Color("8fe6ff"))
	for i in 12:
		var a=fposmod(i*.44+time*.38,1.)
		diamond(p+Vector2(sin(i*7.+a)*39,-18.-a*94),3.*sin(a*PI),c)
	var y=p.y-180
	frame(Rect2(p.x-69,y-21,138,32),c,Color("071321ed"))
	text(tr2("烬火  ·  攻击翻倍","Ember   ×2 ATK") if index==0 else tr2("清泉  ·  生命 +40","Spring   +40 HP"),p.x,y,15,c)
	if near:
		frame(Rect2(p.x-41,437,82,26),c,INK)
		text(tr2("E   入门","E   Enter"),p.x,456,14,IVORY)

func ground_fx():
	for p in sim.centers:
		var r=sim.radius
		var locked=sim.cast<=Arena.LOCK
		var c=RED if locked else GOLD
		var t=clampf(1.-sim.cast/sim.duration,0.,1.)
		oval(p,r,Color(c,.16+t*.15))
		draw_set_transform(p,0,Vector2(1.,r.y/r.x))
		for j in 6:draw_arc(Vector2.ZERO,r.x-j*2.,0,TAU,96,Color(c,.17-j*.025),2.4,true)
		draw_arc(Vector2.ZERO,r.x,0,TAU,96,c,2.,true)
		draw_arc(Vector2.ZERO,r.x*(1.-t),0,TAU,64,Color(c,.8),2.,true)
		for i in 8:
			var a=TAU*i/8.
			draw_arc(Vector2.ZERO,r.x-6,a+.05,a+.55,14,Color(IVORY,.82 if locked else .4),1.6,true)
			diamond(Vector2.from_angle(a)*(r.x-6),5. if locked else 2.,IVORY)
		draw_set_transform(Vector2.ZERO)
	if sim.spell>0.:
		var t=1.-sim.spell/.23
		var p=sim.pos
		oval(p,Arena.PULSE,Color(MINT,sim.spell*.55))
		draw_set_transform(p,0,Vector2(1,.595))
		for j in 3:
			var a=time*5.+j*TAU/3.
			draw_arc(Vector2.ZERO,48+100*t,a,a+1.62,38,Color(MINT,1.-t*.78),5.*(1-t)+1.2,true)
		draw_set_transform(Vector2.ZERO)

func courier():
	var p=sim.pos
	var stride=absf(sin(time*11.)) if moving else 0.
	var jab=sin(PI*sim.spell/.23)
	var h=98.+sin(time*3.)*1.5-stride*3.
	var anchor=p-Vector2(0,stride*6)
	var tilt=(.035*stride+.105*jab+.011*sin(time*3.))*sim.face
	shadow(p,55.)
	if sim.dash_left>0.:
		for i in [3,2,1]:sprite(FOX,anchor-sim.travel*18*i,h,tilt,sim.face,Color(.45,1.,.92,.46-i*.11))
	if sim.shield>0.:glow(p-Vector2(0,46),72.,Color(MINT,.68))
	sprite(FOX,anchor,h,tilt,sim.face,Color.WHITE if sim.flash<.12 else Color(1.5,.8,.8,1))
	var lantern=anchor+Vector2(sim.face*(51.+jab*4),-39.)
	glow(lantern,21.+jab*17.,Color(MINT,.56))
	if sim.spell>0.:
		for i in 12:
			var spread=1.-sim.spell/.23
			var dir=Vector2.from_angle(TAU*i/12.)
			var tail=lantern+dir*spread*61.
			hairline(tail,tail-dir*21.,MINT)
			diamond(tail,3.,IVORY)

func sentry():
	var p=sim.foe
	var boss=sim.state=="keeper"
	var t=sin(PI*sim.cast/sim.duration)
	var face=1 if sim.pos.x<p.x else -1
	var h=(160.+t*8. if boss else 84.)+sin(time*3.)*2.2
	var float_y=0. if boss else 15.+sin(time*3.)*5.
	shadow(p,76. if boss else 35.)
	var anchor=p-Vector2(-face*sim.hit*45.,float_y)
	if sim.cast>0.:glow(anchor-Vector2(0,h*.5),h*.66,Color(RED,t*.44))
	sprite(LORD if boss else FIEND,anchor,h,face*(t*.095-.02),face,Color(1.6,1.32,1.15) if sim.hit>0. else Color.WHITE)
	if sim.hit>0.:
		var impact=anchor-Vector2(32.*face,h*.43)
		glow(impact,39.,Color("fff3b9b8"))
		for i in 9:
			var dir=Vector2.from_angle(i*2.399)
			hairline(impact+dir*3.,impact+dir*(40+i*3),IVORY)
	if not boss and started and sim.foe_hp<sim.foe_max:
		meter(Rect2(p.x-35,anchor.y-h-13,70,7),float(sim.foe_hp)/sim.foe_max,RED)

func meter(box,value,c):
	frame(box,Color("c6a169"),Color("08101e"),minf(5.,box.size.y*.4))
	var b=box.grow(-2.)
	b.size.x*=clampf(value,0.,1.)
	if b.size.x>1:
		grad(b,c,c.darkened(.5))
		draw_line(b.position,Vector2(b.end.x,b.position.y),c.lightened(.42),1.)
		if b.size.y>6.:
			for i in 4:
				var at=box.position+Vector2(box.size.x*(i+1)/5.,2)
				draw_line(at,at+Vector2(0,box.size.y-4),Color("42192072"),1.)

func portrait(p):
	draw_circle(p,31.,Color("0b192a"),true,-1,true)
	var path=PackedVector2Array()
	var uv=PackedVector2Array()
	for j in 68:
		var v=Vector2.from_angle(TAU*j/68.)
		path.append(p+v*28.)
		uv.append((Vector2(398,239)+v*144)/cast_atlas.get_size())
	draw_polygon(path,PackedColorArray([Color.WHITE]),uv,cast_atlas)
	draw_arc(p,29.,0,TAU,68,GOLD,1.6,true)
	draw_arc(p,32.,.73,5.55,68,Color("cf9d5f"),1.,true)
	for i in [-1,1]:diamond(p+Vector2(i*32,0),4.,GOLD)

func heading(message,x,y,size,arm):
	for side in [-1,1]:
		var edge=Vector2(x+side*arm,y-size*.33)
		hairline(edge,edge+Vector2(54*side,0),GOLD)
		diamond(edge,4.,GOLD)
	text(message,x,y,size,IVORY,true,arm*2-9)

func action(x,key,label,cd,max_cd,c,icon,compact):
	var a=Vector2(x,523 if compact else 503)
	if compact and icon>0:
		if cd>0.:text("%.1f"%maxf(.1,ceilf(cd*10.)/10),a.x-31,528,13,c)
		else:diamond(a-Vector2(22,0),4.,c)
		icon=0
	if icon>0:
		var center=a-Vector2(35,0)
		draw_circle(center,20.,Color("091a29"),true,-1,true)
		draw_arc(center,20.,0,TAU,52,Color("996e46"),1.5,true)
		draw_arc(center,18.,-PI*.5,TAU*(1.-cd/max_cd)-PI*.5,56,c,1.5,true)
		if cd>0.:text("%.1f"%maxf(.1,ceilf(cd*10.)/10),center.x,508,13)
		elif icon==1:
			sprite(Rect2(483,322,117,189),center+Vector2(0,13.),28.)
			glow(center,14.,Color(MINT,.36))
		else:
			for i in [-1,1]:
				var b=center+Vector2(i*4.,0.)
				draw_polyline(PackedVector2Array([b+Vector2(-4,-9),b+Vector2(4,0),b+Vector2(-4,9)]),c,2.6,true)
	var w=54. if key.length()>2 else 34.
	frame(Rect2(a.x-8,a.y-11,w,22),Color("967a54"),Color("172739"),4.)
	text(key,a.x-8+w/2.,a.y+5,12)
	text(label,a.x+w+22,a.y+6,15,c if cd<=0. else Color("bac4d4"),false,49)

func hud():
	frame(Rect2(52,17,196,54),Color("966c43"),Color("071222df"),9.)
	portrait(Vector2(49,44))
	text(tr2("提 灯 使","Courier"),117,37,15,IVORY,true,65)
	text("%d / 100"%sim.hp,202,37,13,IVORY)
	meter(Rect2(84,43,153,12),sim.hp/100.,RED)
	meter(Rect2(85,58,139,7),1.-sim.arm/.38,MINT)
	if sim.state=="keeper":
		heading(tr2("镇灯将  ·  赤獠","Crimson Warden"),480,36,22,93)
		meter(Rect2(326,46,308,13),float(sim.foe_hp)/sim.foe_max,Color("fe514b"))
		for i in [-1,1]:diamond(Vector2(480+158*i,52),6.,GOLD)
		text(tr2("二  阶","PHASE II") if sim.foe_hp<=8 else tr2("一  阶","PHASE I"),480,76,13,IVORY)
	else:
		heading(tr2("月 门 岔 路","Two Paths") if sim.state=="gate" else tr2("夜 渡 长 桥","Lantern Bridge"),480,41,23,86)
		text(tr2("靠近月门，按 E 选择","Approach a gate and press E") if sim.state=="gate" else tr2("击退灯妖","Repel the lantern"),480,65,14,GOLD)
	frame(PAUSE,GOLD if PAUSE.has_point(cursor) else Color("a77c50"),Color("081423e2"))
	text(tr2("P   暂停","P  Pause"),906,40,14)
	var compact=false
	for target in sim.centers:
		if target.y+sim.radius.y>=478.:compact=true
	if compact:
		grad(Rect2(0,507,960,33),Color("06112600"),Color("040b19fe"))
	else:
		hairline(Vector2(480,474),Vector2(188,474),Color("d8ac70a0"))
		hairline(Vector2(480,474),Vector2(772,474),Color("d8ac70a0"))
		diamond(Vector2(480,474),3.,GOLD)
	action(284,"WASD",tr2("移动","Move"),0.,1.,IVORY,0,compact)
	if sim.state=="gate":action(486,"E",tr2("入门","Enter"),0.,1.,GOLD,1,compact)
	else:action(486,"J",tr2("灯鸣","Pulse"),sim.arm,.38,MINT,1,compact)
	action(658,tr2("空格","Space"),tr2("闪避","Dodge"),sim.dash,Arena.DASH_CD,GOLD,2,compact)

func banner():
	if modal():
		draw_rect(Rect2(0,0,960,540),Color("020a18ab"))
		var s=tr2("暂  歇","Paused") if sim.paused else (tr2("灯 火 未 熄","The Light Returns") if sim.state=="won" else tr2("灯 火 已 逝","Light Fades"))
		heading(s,480,236,41,150)
		text(tr2("按 P 继续旅程","Press P to resume") if sim.paused else tr2("按 R 重回渡口","Press R to restart"),480,281,17,GOLD)
	else:
		grad(Rect2(0,0,960,264),Color("020a18ba"),Color("03122400"))
		var title=ProjectSettings.get_setting("application/config/name")
		if title=="Lantern Pass" or title=="灯火渡":title=tr2("灯 火 渡","Lantern Pass")
		heading(title,480,114,55,176)
		text(tr2("一 盏 灯，照 两 条 归 路","One lantern. Two ways home."),480,149,16,GOLD,true)
	var hot=CTA.has_point(cursor)
	frame(CTA.grow(3.),GOLD,Color("081624e8"),10.)
	frame(CTA,Color("ffdf99"),Color("733e29") if hot else Color("18304a"),8.)
	for side in [-1,1]:diamond(Vector2(480+side*76,420),4.,GOLD)
	var msg=tr2("踏 入 渡 口","Enter the pass") if not started else (tr2("继 续","Resume") if sim.paused else tr2("再 战","Try again"))
	text(msg,480,427,20,IVORY,true,134)
	text(tr2("回车确认    ·    WASD 移动    ·    J 灯鸣    ·    空格闪避","Enter to confirm    ·    WASD to move    ·    J to pulse    ·    Space to dodge"),480,501,14,IVORY,false,650)

func _draw():
	horizon()
	ground_fx()
	if sim.state=="gate":
		gate(0)
		gate(1)
	if sim.state in ["hunt","keeper"] and sim.foe.y>sim.pos.y:
		courier()
		sentry()
	else:
		if sim.state in ["hunt","keeper"]:sentry()
		courier()
	if sim.flash>0:grad(Rect2(0,320,960,220),Color(RED,0.),Color(RED,sim.flash*1.3))
	if not started or modal():banner()
	else:hud()
