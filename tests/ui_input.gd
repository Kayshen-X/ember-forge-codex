extends SceneTree

var bad=0

func expect(ok,what):
	if not ok:
		printerr("FAIL ",what)
		bad+=1

func _initialize():
	call_deferred("test")

func click(scene,p):
	var e=InputEventMouseButton.new()
	e.position=p
	e.button_index=MOUSE_BUTTON_LEFT
	e.pressed=true
	scene._input(e)

func test():
	var scene=load("res://watch.tscn").instantiate()
	root.add_child(scene)
	current_scene=scene
	await process_frame
	expect(not scene.started,"opening")
	click(scene,Vector2(418,424))
	expect(scene.started,"start control")
	click(scene,Vector2(889,35))
	expect(scene.sim.paused,"pause button")
	var t=scene.sim.age
	await physics_frame
	await physics_frame
	expect(scene.sim.age==t,"pause timer")
	click(scene,Vector2(418,424))
	expect(not scene.sim.paused,"resume")
	scene.sim.state="lost"
	click(scene,Vector2(460,421))
	expect(scene.sim.state=="hunt" and scene.sim.hp==100,"replay")
	var e=InputEventKey.new()
	e.pressed=true
	e.physical_keycode=KEY_P
	scene._input(e)
	expect(scene.sim.paused,"key pause")
	scene._input(e)
	e.physical_keycode=KEY_SPACE
	scene._input(e)
	await physics_frame
	await physics_frame
	expect(scene.sim.dash>0.,"key dodge")
	e.physical_keycode=KEY_R
	scene._input(e)
	expect(not scene.started and scene.sim.dash==0.,"key restart")
	print("UI_INPUT failures=",bad)
	quit(bad)
