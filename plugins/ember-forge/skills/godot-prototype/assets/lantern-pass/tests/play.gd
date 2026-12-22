extends SceneTree
const Arena=preload("res://loop.gd")
const DT=1./60.
var failures=0
func _initialize():call_deferred("verify")

func expect(ok,note):
	if not ok:
		printerr("FAIL ",note)
		failures+=1

func drive(seed_id,route):
	var a=Arena.new(seed_id)
	var saw_gate=false
	var saw_late=false
	var actions=0
	for i in 5400:
		if a.state in ["won","lost"]:break
		if a.state=="gate":
			if not saw_gate:
				saw_gate=true
				for j in 60:a.step(DT,Vector2.ZERO,false,false,false)
				expect(a.state=="gate" and a.route==-1,"manual exit")
			var go=a.distance_to_gate()==route
			a.step(DT,a.pos.direction_to(a.GATES[route]),false,false,go)
			continue
		var dir=a.pos.direction_to(a.foe)
		var evade=a.cast>0. and a.cast<.22 and a.dash<=0. and a.danger(a.pos)
		if evade:
			dir=Vector2(0.,1. if a.pos.y<372. else -1.)
			actions+=1
		elif a.pos.distance_to(a.foe)<76.:dir=Vector2.ZERO
		if a.centers.size()==2:saw_late=true
		a.step(DT,dir,true,evade,false)
	expect(saw_gate and a.route==route and a.state=="won","branch completion")
	expect(a.power==(2 if route==0 else 1),"reward exactly once")
	expect(saw_late and actions>0,"phase and dodge")
	print("SAMPLE ",JSON.stringify({"seed":seed_id,"tier":0,"route":route,"driver":"gate-v1","time":a.age,"hits":a.wounds,"damage":a.damage,"hp":a.hp,"rooms":2 if a.state=="won" else 0,"end":"win" if a.state=="won" else "loss"}))

func verify():
	var a=Arena.new()
	a.foe=a.pos+Vector2(60,0)
	a.step(DT,Vector2.RIGHT,false,true,false)
	var cd=a.dash
	var before=a.pos
	a.paused=true
	a.step(2.,Vector2.LEFT,true,true,false)
	expect(a.pos==before and a.dash==cd,"pause")
	a.paused=false
	for i in 32:a.step(DT,Vector2.RIGHT,false,true,false)
	expect(a.dash<cd and a.shield==0. and a.foe_hp==6,"no chained dodge or collision damage")
	for i in 2400:a.step(DT,Vector2.ZERO,false,false,false)
	expect(a.state=="lost","one life")
	for seed_id in [43,71,112]:
		for route in 2:drive(seed_id,route)
	print("LANTERN_CHECK failures=",failures)
	quit(0 if failures==0 else 1)
