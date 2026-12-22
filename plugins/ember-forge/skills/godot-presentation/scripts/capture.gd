# Pass as --script to a Godot 4 editor. Supports --ef-case=<id> in user arguments.
extends SceneTree

func _initialize():
	call_deferred("capture")

func fail(reason):
	printerr("CAPTURE FAILED ",reason)
	quit(2)

func capture():
	var out=OS.get_environment("EF_CAPTURE_DIR")
	if out.is_empty() or DisplayServer.get_name()=="headless":
		fail("Need a graphical display and EF_CAPTURE_DIR")
		return
	var count=maxi(1,int(OS.get_environment("EF_CAPTURE_FRAMES")))
	var entry=ProjectSettings.get_setting("application/run/main_scene","")
	if entry.is_empty() or not ResourceLoader.exists(entry):
		fail("Main scene not found")
		return
	var scene=load(entry).instantiate()
	root.add_child(scene)
	current_scene=scene
	Input.mouse_mode=Input.MOUSE_MODE_HIDDEN
	var key=""
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--ef-case="):key=arg.trim_prefix("--ef-case=")
	if not key.is_empty():
		if not scene.has_method("ef_preview") or scene.call("ef_preview",key)!=true:
			fail("Scene does not support case "+key)
			return
	for i in count:
		await process_frame
		RenderingServer.force_draw(false,1./60.)
	var im=root.get_texture().get_image()
	var file=out.path_join("frame.png")
	if im==null or im.is_empty() or FileAccess.file_exists(file):
		fail("Frame empty or file exists")
		return
	if DirAccess.make_dir_recursive_absolute(out)!=OK or im.save_png(file)!=OK:
		fail("Cannot write frame")
		return
	print("EF_CAPTURE_OK size=",im.get_size()," frames=",count," case=",key)
	quit()
