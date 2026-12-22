extends RefCounted
# One deterministic, presentation-free simulation. The keyboard, showcase and
# regression driver supply the same four controls to step().
const BOUNDS=Rect2(58,300,844,144)
const GATES=[Vector2(271,365),Vector2(689,365)]
const PULSE=Vector2(148,88)
const DASH_CD=1.5
const IMMUNE=.22
const LOCK=.36
var rng=RandomNumberGenerator.new()
var state="hunt"
var pos=Vector2(234,390)
var foe=Vector2(677,354)
var face=1
var hp=100
var foe_hp=6
var foe_max=6
var arm=0.
var spell=0.
var dash=0.
var dash_left=0.
var shield=0.
var travel=Vector2.RIGHT
var wait=.86
var cast=0.
var duration=1.
var centers=[]
var radius=Vector2(89,50)
var hit=0.
var flash=0.
var age=0.
var route=-1
var power=1
var wounds=0
var damage=0
var paused=false
var second_due=false

func _init(seed_value=43):
	rng.seed=seed_value

func distance_to_gate():
	for i in GATES.size():
		if pos.distance_to(GATES[i])<65:return i
	return -1

func danger(point):
	for p in centers:
		if ((point-p)/radius).length_squared()<=1.:return true
	return false

func step(dt,move,pulse,evade,enter):
	if paused or state in ["won","lost"]:return
	age+=dt
	for key in ["arm","spell","dash","shield","hit","flash"]:
		set(key,maxf(0.,get(key)-dt))
	if absf(move.x)>.05:face=1 if move.x>0 else -1
	if evade and dash<=0.:
		dash=DASH_CD
		dash_left=.17
		shield=maxf(shield,IMMUNE)
		travel=move.normalized() if move.length()>.1 else Vector2(face,0.)
	if dash_left>0.:
		dash_left=maxf(0.,dash_left-dt)
		pos+=travel*dt*722.
	else:pos+=move.limit_length(1.)*dt*242.
	pos=pos.clamp(BOUNDS.position,BOUNDS.end)
	if state=="gate":
		var path=distance_to_gate()
		if enter and path>=0:
			# Commit the branch before granting its reward.
			state="keeper"
			route=path
			if path==0:power=2
			else:hp=mini(100,hp+40)
			foe_hp=17
			foe_max=17
			foe=Vector2(775 if path==0 else 185,343)
			wait=.84
		return
	if pulse and arm<=0. and dash_left<=0.:
		arm=.38
		spell=.23
		if ((foe-pos)/PULSE).length_squared()<=1.:
			var prior=foe_hp
			foe_hp=maxi(0,foe_hp-power)
			if state=="keeper" and prior>8 and foe_hp<=8:
				second_due=true
			hit=.14
			if foe_hp==0:
				state="gate" if route<0 else "won"
				cast=0.
				centers.clear()
				return
	var late=state=="keeper" and foe_hp<=8
	if cast>0.:
		cast=maxf(0.,cast-dt)
		# Aim follows during anticipation and is committed for the last 360 ms.
		if cast>LOCK:centers[0]=pos
		if cast<=0.:
			if danger(pos) and shield<=0.:
				var cost=14 if route<0 else 22
				damage+=mini(hp,cost)
				hp=maxi(0,hp-cost)
				wounds+=1
				flash=.24
				shield=.62
				if hp<=0:state="lost"
			wait=rng.randf_range(.46,.78) if late else rng.randf_range(.67,.96)
			centers.clear()
		return
	# Finish the current tell before scheduling the second-phase attack.
	if second_due:
		second_due=false
		wait=minf(wait,.12)
	wait-=dt
	var speed=156. if late else 113.
	if foe.distance_to(pos)>90:foe=foe.move_toward(pos,speed*dt)
	if wait<=0.:
		duration=.80 if late else 1.08
		cast=duration
		radius=Vector2(114,62) if route>=0 else Vector2(89,50)
		centers=[pos]
		if late:centers.append(Vector2(clampf(pos.x+face*167,60,900),pos.y))
