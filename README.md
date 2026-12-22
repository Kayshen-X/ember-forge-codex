<p align="center">
  <img src="plugins/ember-forge/assets/icon.png" alt="" width="86">
</p>

<h1 align="center">余烬工坊 · Ember Forge</h1>

<p align="center">
  用 Codex 制作 Godot 4 动作游戏，在本机工作台里试玩、取帧、检查画面。
</p>

<p align="center">
  <b>简体中文</b> · <a href="README.en.md">English</a> ·
  <a href="https://github.com/Kayshen-X/ember-forge-codex/releases/latest">下载发行包</a> ·
  <a href="VERIFICATION.md">验证记录</a>
</p>

## 在 Codex 里开始

把下面这句话复制到有本机终端权限的 Codex 会话中。

```text
请按 https://github.com/Kayshen-X/ember-forge-codex 的 README 安装余烬工坊，检查插件已启用，打开本机图形工作台并给我可访问的链接。保留已有工程和其他插件配置。
```

安装完成后，**新开一个 Codex 会话**。在对话框发送下面这句话，以后也用它重新打开工作台。

```text
用 $ember-forge:godot-studio 打开余烬工坊，加载内置样例《灯火渡》。
```

看到「灯火渡」就可以点 **运行游戏**。点 **新建工程** 会在用户主目录下的 `EmberForge/<工程名>/` 创建一份独立副本，方便在本地学习、调试和测试。

## 《灯火渡》Demo 版权声明

**© 2026 [Kayshen-X](https://github.com/Kayshen-X)。随附游戏 Demo《灯火渡》（Lantern Pass）的著作权归本人所有，保留所有权利。**

你可以在本地试玩、阅读代码，并为个人学习和测试修改副本。仓库公开、下载 Demo 或点击「新建工程」均不授予续作开发权、发行权或商业使用权。

**除法律另有规定外，未经本人事先书面授权，使用《灯火渡》中受著作权保护的角色形象、美术素材、剧情、代码等内容制作或发行续作、前传、外传、重制版、移植版、换皮版等衍生作品，均属侵权。** 免费发布、注明出处或更换作品名称不能替代授权。

本声明仅针对《灯火渡》Demo，不限制你使用余烬工坊独立创作自己的游戏。第三方组件的权利归各自权利人所有。

![余烬工坊首页，含运行游戏、新建工程、画廊、通关测试和视觉验收](plugins/ember-forge/assets/studio.png)

## 手动安装 Codex 插件

需要 [支持插件的 Codex CLI](https://developers.openai.com/codex/cli/)、Git 和 Python 3.10 或更高版本。工作台只用 Python 标准库。**试玩、自动测试与取帧**需要 [Godot 4 标准版](https://godotengine.org/download/)，取帧还需要图形环境。只查看随附实机图、创建工程或做评审可以暂不安装引擎。

在系统终端执行以下命令。第一条添加 GitHub 市场，第二条安装插件，第三条检查安装结果。

```sh
codex plugin marketplace add Kayshen-X/ember-forge-codex --ref main
codex plugin add ember-forge@ember-game-tools
codex plugin list --marketplace ember-game-tools --json
```

确认输出中 `pluginId` 为 `ember-forge@ember-game-tools`，且 `installed` 和 `enabled` 都为 `true`。然后新开会话。在 Codex CLI 中可用 `/plugins` 查看插件。桌面端若仍显示旧列表，重启应用，再进入同一账号的新会话。

| 在哪里输入 | 使用什么 |
| --- | --- |
| 终端 | `codex plugin …` 用于安装、更新和卸载 |
| Codex 对话框 | `$ember-forge:godot-studio` 等技能名加上具体要求 |
| 工作台「技能库」 | 选择技能、编辑并复制任务，粘贴回 Codex 发出 |

插件通过本仓库的 [Codex 市场清单](.agents/plugins/marketplace.json) 分发。可参考 OpenAI 的[市场来源配置](https://developers.openai.com/plugins/build/plugins)与[插件使用说明](https://learn.chatgpt.com/docs/plugins)。

<details>
<summary>从发行 ZIP 安装，或在本地开发插件</summary>

在 [Releases](https://github.com/Kayshen-X/ember-forge-codex/releases/latest) 下载文件名以 `-marketplace.zip` 结尾的完整包，解压到固定位置。进入含 `README.md` 和 `.agents/plugins/marketplace.json` 的目录运行下面三条命令。也可以从 Git 克隆的仓库根目录执行。

```sh
codex plugin marketplace add .
codex plugin add ember-forge@ember-game-tools
codex plugin list --marketplace ember-game-tools --json
```

保留这个目录。单独的 `-plugin.zip` 仅含插件本体，没有市场清单。两种来源选一种即可。电脑上已有同名市场时，先用 `codex plugin marketplace list` 核对来源。

</details>

## 给 Codex 的六个任务示例

在你要修改的工程目录中启动 Codex。以下每一行都能直接复制到对话框。涉及已有项目时，先告诉 Codex 哪个目录里有 `project.godot`。

| 技能 | 可直接发送的任务 |
| --- | --- |
| 工作台 | 用 `$ember-forge:godot-studio` 加载当前目录的 Godot 工程，打开工作台，把本机链接发给我。 |
| 原型与关卡 | 用 `$ember-forge:godot-prototype` 在新目录做一个可玩的横版冒险。打完第一场，走到两扇门前按键选路。两条路都实际跑一遍。 |
| 战斗与平衡 | 用 `$ember-forge:godot-combat` 检查为什么闪避能无限连。覆盖换装、暂停和减冷却，修复后用同一批种子复测。 |
| 画面与手感 | 用 `$ember-forge:godot-presentation` 修复首领预警压住底栏的问题。分别在 960×540 和 1600×900 给我同一镜头的实机前后对比。 |
| 叙事与翻译 | 用 `$ember-forge:godot-story` 把序章的第一段解释改成一次有后果的选择，检查跳过、回看、字幕与翻译占位符。 |
| 测试与发行 | 用 `$ember-forge:godot-release` 检查试玩版和完整版的关卡边界及导出包，区分已启动的平台和只检查过的归档。 |

### 跑通第一轮

1. 在工作台上点 **通关测试**。《灯火渡》用三组种子各跑烬火和清泉两条路线，全部通过时显示 6 / 6。
2. 点 **实机取帧**，选「贴边预警」与 960×540。打开原图，检查危险范围、角色和按键提示。
3. 在 **视觉验收** 中逐项选择通过或返工，写下具体位置，保存并导出 Markdown。将截图与意见交给 Codex 的画面技能修改，再用相同镜头取帧。每张图的评审按图像指纹保存。

![《灯火渡》实机画面，首领在桥上释放双重范围预警](plugins/ember-forge/assets/lantern.png)

**样例操作**　回车开始，WASD 或方向键移动，J 灯鸣，空格闪避，E 入门，P 暂停，R 重开。《灯火渡》包含一轮小怪、一次选门和两阶段首领战，适合验证玩法和反馈。它从《余烬钟楼》的制作经验提炼而来，使用[独立的美术素材](plugins/ember-forge/skills/godot-prototype/references/art.md)。

**自己的工程**　随附的九个镜头和六组通关样本属于《灯火渡》。普通工程默认检查无窗口启动 120 帧、截取主场景。要复现特定状态，可参考[取帧约定](plugins/ember-forge/skills/godot-presentation/SKILL.md)和[视觉交付标准](plugins/ember-forge/skills/godot-presentation/references/quality.md)。工作台保留各工程的独立截图与记录，不会给新工程套用样例的测试结果。

## 独立启动与排查

从仓库根目录或完整市场包根目录启动。macOS 可双击 `plugins/ember-forge/studio/open.command`，Windows 可双击同目录的 `open.cmd`。下列命令在 Windows 可将 `python3` 换成 `py -3`。

```sh
python3 -B plugins/ember-forge/studio/launch.py
```

指定已有工程、自定义工作区与引擎时，按需替换以下路径。工作区用于存放新工程和检查结果，请选择 Godot 工程以外的目录。

```sh
python3 -B plugins/ember-forge/studio/launch.py --project "/path/to/game" --workspace "/path/to/projects" --godot "/path/to/godot"
```

| 遇到的问题 | 处理方法 |
| --- | --- |
| 看不到技能 | 检查 `codex plugin --help`，确认当前客户端支持插件，再核对安装状态并新建会话。 |
| 旧链接拒绝连接 | 工作台仅监听 `127.0.0.1`，默认使用动态端口，空闲约两小时后退出。重新调用工作台技能，使用当次链接。手动启动时保留终端，按 Ctrl+C 停止。 |
| 界面显示未连接引擎 | 把 Godot 4 加入 PATH，设置 `GODOT` 环境变量，或用 `--godot` 指向编辑器。macOS 可以传入 Godot.app。 |
| 想找回截图和评审 | 查看工作区下的 `.ember-forge/`。工作台只展示各镜头的当前图，先前的取帧文件仍在输出目录。 |
| 只想打印链接 | 启动脚本追加 `--no-browser`。需要固定端口时可指定 `--port 18746`，前提是端口未被占用。 |

工作台在本机运行。新建工程会创建独立副本，试玩存档仅在临时副本中使用。**只运行可信项目**。导入、试玩、测试和截图会执行项目代码，临时目录无法隔离系统调用和网络访问。

## 更新与卸载

对于上面通过 GitHub 添加的市场，刷新来源并安装新版。使用本地目录的用户先更新该目录，再执行第二条命令。

```sh
codex plugin marketplace upgrade ember-game-tools
codex plugin add ember-forge@ember-game-tools
```

卸载插件时执行第一条命令。若不再使用此市场，再执行第二条命令。

```sh
codex plugin remove ember-forge@ember-game-tools
codex plugin marketplace remove ember-game-tools
```

## 开发与验证

[六个技能](plugins/ember-forge/skills/)各自包含 `SKILL.md` 和参考资料。修改插件元信息时同步更新[通用清单](plugins/ember-forge/plugin.json)和[兼容清单](plugins/ember-forge/.codex-plugin/plugin.json)。以下命令在仓库根目录执行，使用尚不存在的输出目录。

```sh
python3 -B -m unittest discover -s tests -v
python3 tools/package.py ../ember-forge-dist
```

<details>
<summary>用脚本生成并验证《灯火渡》</summary>

```sh
python3 plugins/ember-forge/skills/godot-prototype/scripts/create_slice.py ../lantern-pass
python3 plugins/ember-forge/skills/godot-release/scripts/godot_check.py ../lantern-pass --mode test --script ../lantern-pass/tests/play.gd --expect "LANTERN_CHECK failures=0" --out ../lantern-check -- --sandbox
python3 plugins/ember-forge/skills/godot-release/scripts/godot_check.py ../lantern-pass --mode capture --script plugins/ember-forge/skills/godot-presentation/scripts/capture.gd --resolution 960x540 --out ../lantern-shot -- --sandbox --ef-case=keeper
```

用 Godot 打开生成的 `../lantern-pass/project.godot`。自动测试日志在 `../lantern-check/test.log`，截图在 `../lantern-shot/frames/frame.png`。详细测试范围与平台限制见[验证记录](VERIFICATION.md)。

</details>
