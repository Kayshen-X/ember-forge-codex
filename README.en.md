<p align="center">
  <img src="plugins/ember-forge/assets/icon.png" alt="" width="86">
</p>

<h1 align="center">Ember Forge</h1>

<p align="center">
  Make a Godot 4 action game with Codex. Play it, capture real frames and review the results in a local workbench.
</p>

<p align="center">
  <a href="README.md">简体中文</a> · <b>English</b> ·
  <a href="https://github.com/Kayshen-X/ember-forge-codex/releases/latest">Releases</a> ·
  <a href="VERIFICATION.md">Test notes (Chinese)</a>
</p>

## Start in Codex

Paste this into a local Codex session with terminal access.

```text
Install Ember Forge from https://github.com/Kayshen-X/ember-forge-codex following README.en.md. Verify the plugin is enabled, open its local studio and give me the live URL. Preserve existing projects and other plugin settings.
```

**Start a new Codex session after installation.** Use this prompt to open the workbench again.

```text
Use $ember-forge:godot-studio to open the local workbench with the built-in Lantern Pass demo.
```

The workbench interface and skill guides are in Simplified Chinese. Click **运行游戏** to play. Click **新建工程** to create a separate local copy for study, debugging and testing under `EmberForge/<project name>/` in your home directory.

## Lantern Pass demo copyright

**© 2026 [Kayshen-X](https://github.com/Kayshen-X). I own the copyright in the bundled game demo Lantern Pass (《灯火渡》). All rights reserved.**

You may play the demo locally, study its code and modify a local copy for personal learning and testing. Public access to the repository, downloading the demo or clicking **新建工程** does not grant permission to develop sequels, distribute the demo or use it commercially.

**Except where permitted by law, using protected content from Lantern Pass, including its character designs, artwork, story or code, to create or distribute a sequel, prequel, spin-off, remake, port, reskin or other derivative work without my prior written permission constitutes copyright infringement.** Free distribution, attribution or a change of title does not replace permission.

This notice applies only to the Lantern Pass demo. You can use Ember Forge to create your own original games independently. Third-party components remain the property of their respective rights holders.

![Ember Forge home screen, scene gallery and test controls](plugins/ember-forge/assets/studio.png)

## Install from a terminal

Use a [Codex CLI with plugin support](https://developers.openai.com/codex/cli/), Git and Python 3.10 or later. The studio uses the Python standard library. You can browse the gallery and create projects without the engine. Install the [standard Godot 4 editor](https://godotengine.org/download/) for play, checks and captures. Rendering requires a graphical display.

```sh
codex plugin marketplace add Kayshen-X/ember-forge-codex --ref main
codex plugin add ember-forge@ember-game-tools
codex plugin list --marketplace ember-game-tools --json
```

Look for `ember-forge@ember-game-tools` with both `installed` and `enabled` set to `true`. Start a new session. Use `/plugins` in the CLI to browse installed plugins. Restart the desktop app if it still shows an older list. See OpenAI's [marketplace guide](https://developers.openai.com/plugins/build/plugins) and [plugin usage notes](https://learn.chatgpt.com/docs/plugins).

**ZIP installation**　Download the `-marketplace.zip` file from [Releases](https://github.com/Kayshen-X/ember-forge-codex/releases/latest). Extract it to a permanent location. From the directory containing `.agents/plugins/marketplace.json`, run `codex plugin marketplace add .` in place of the first command above, then run the remaining two commands. The smaller `-plugin.zip` contains the plugin only.

## Six skills to try

Send these in the Codex chat box. You can also open **技能库** in the studio, edit a task, copy it and paste it into Codex.

| Skill | Example prompt |
| --- | --- |
| Studio | Use `$ember-forge:godot-studio` to open the Godot project in the current folder and return the local URL. |
| Prototype | Use `$ember-forge:godot-prototype` to create a playable adventure in a new directory. Let me walk to either gate after combat. Test both paths. |
| Combat | Use `$ember-forge:godot-combat` to reproduce unlimited dodging with cooldown reductions, pausing and equipment swaps. Retest with the same seeds. |
| Presentation | Use `$ember-forge:godot-presentation` to fix the boss warning obscuring the hotbar. Capture before and after at 960×540 and 1600×900. |
| Story | Use `$ember-forge:godot-story` to make the opening choice matter. Check skipping, replay, subtitles and translation placeholders. |
| Release | Use `$ember-forge:godot-release` to verify demo boundaries and export archives. List which builds were launched on native hardware. |

## First playthrough

Lantern Pass includes one enemy encounter, two gates with different rewards and a two-phase boss. Press Enter to start, WASD or arrows to move, J to pulse, Space to dodge, E to enter a gate, P to pause and R to restart. The demo falls back to English if its system font lacks Chinese glyphs. Use `-- --en` when running the game from Godot to force English.

![Lantern Pass running in Godot with two simultaneous enemy attacks](plugins/ember-forge/assets/lantern.png)

1. **通关测试** runs three seeds through each of two routes. A complete run shows six wins.
2. **实机取帧** captures a real frame. Select **贴边预警** at 960×540 to inspect the danger zone near the bottom HUD.
3. **视觉验收** lets you mark each item as pass or rework and export Markdown notes. Reviews are keyed by project, scene and image digest. Share the image and notes with Codex, then capture the same scene again.

The nine bundled shots and six playthroughs belong to the demo. Ordinary projects start with a 120-frame headless smoke check and main-scene capture. Review files live in `.ember-forge/` under your workspace.

## Run the studio directly

From the repository root or extracted marketplace directory, run the launcher. On Windows use `py -3` in place of `python3`. You can also open `plugins/ember-forge/studio/open.command` on macOS or `open.cmd` on Windows.

```sh
python3 -B plugins/ember-forge/studio/launch.py
```

- Use `--project "/path/to/game"` for a current project. Use `--workspace "/path/to/projects"` for an output folder outside any Godot project.
- Set `GODOT` or pass `--godot "/path/to/godot"` when the editor is outside PATH.
- The studio listens only on 127.0.0.1. Keep the terminal running and use the URL it prints. The port is dynamic by default. After about two hours of inactivity the studio stops. Launch it again to obtain a fresh URL.
- Run only trusted projects. Play uses a disposable copy and does not preserve playtest saves. Project code can still access the host system and network.

## Update or remove

To refresh a GitHub installation, run both commands below and start a new session. For a local marketplace, update its directory first, then run only the second command.

```sh
codex plugin marketplace upgrade ember-game-tools
codex plugin add ember-forge@ember-game-tools
```

To uninstall, remove the plugin. Remove the marketplace only if you no longer need that source.

```sh
codex plugin remove ember-forge@ember-game-tools
codex plugin marketplace remove ember-game-tools
```

## Develop

Run offline tests from the repository root. Choose a new destination outside the checkout for the two ZIP archives and their SHA-256 checksums.

```sh
python3 -B -m unittest discover -s tests -v
python3 tools/package.py ../ember-forge-dist
```
