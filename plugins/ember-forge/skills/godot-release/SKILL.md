---
name: godot-release
description: Godot 4 工程诊断、隔离测试、试玩与完整版本导出、发行包校验和 Steam 本地准备。用户提到能不能玩、Release 与 Debug 差异、跨平台打包或交付证明时使用。
---

# 做到可以复验的交付

**[视觉交付标准](../godot-presentation/references/quality.md)**　发布涉及新增画面的版本时，核对对应版本和分辨率的实机证据。没有看过实际画面就保持视觉未验证，不能用自动化结果代签。

先确定目标是工程、可执行版本、录屏还是商店材料。复用现有构建脚本与预设，识别模板版本和自定义特性。检查用户是否要求修改、发布或仅评估。只在本地准备时不要登录平台、分发安装包或上传。

## 工程检查

S 是本文件所在目录的绝对路径。工具使用 Python 3.10+ 标准库。GODOT 可设置为引擎可执行文件，也可用 --godot。工具默认只读检查 project.godot 和 export_presets.cfg，不运行工程代码。

```sh
python3 "$S/scripts/godot_check.py" ./game
python3 "$S/scripts/godot_check.py" ./game --mode smoke --out ./checks/boot
python3 "$S/scripts/godot_check.py" ./game --mode test --script ./tests/play.gd --expect "LANTERN_CHECK failures=0" --out ./checks/run -- --sandbox
```

最后一条示例的脚本和成功标记属于随附原型。根据真实项目换掉它们。输出选一个位于游戏目录外的新路径。双横线后全部是游戏参数。测试前阅读项目的测试入口、插件与启动代码，明确存档和网络行为。该工具复制游戏目录、切换工作目录与用户环境变量，不能隔离绝对路径、系统 API、网络或任意脚本。只运行可信工程。

## 验证发行包

```sh
python3 "$S/scripts/archive_audit.py" ./dist/game.zip ./dist/game.tar.gz
```

脚本只读校验归档，提供摘要、哈希、危险路径与权限线索。针对特殊布局选择 --require 与 --exclude。通过检查后再用目标平台启动。读取 [交付流程](references/delivery.md) 选择导出、取帧、资源包测试和故障处理。对《余烬钟楼》可读 [原项目入口](references/ember-bell.md)，其他工程先自行发现相同职责。

结论区分静态检查、导入、无窗口启动、自动通关、实际画面、原生设备、签名与平台状态。说明哪一项失败、哪些仍可用。测试输出的绝对路径或设备信息在对外分享前应清理。
