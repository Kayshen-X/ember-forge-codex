---
name: godot-prototype
description: 在 Godot 4 中新建或扩展原创 2D 动作游戏、肉鸽试玩、主动选门与成长系统。适合“给我一个能玩的游戏”“试玩到这里结束，正式版接下一章”和“工坊要有前置”。也处理从原型走向正式项目的改造。
---

# 从能玩的一间房开始

**[视觉交付标准](../godot-presentation/references/quality.md)**　先按标准打磨有代表性的可玩房间。默认原型也要有成套美术、交互反馈和经过实机验证的 HUD。内置素材与状态可作示范，新题材按项目定制。

先确定用户是要构思、修改现有工程还是交付可执行作品。若用户要游戏，做出可操作的循环并亲自运行。先找现有 project.godot、主场景、存档约定和测试入口。已有工程时，沿用它的输入、状态机和美术方向。不要用样例覆盖已有作品。

新项目缺少具体设定时，选择一个有辨识度的幻想、一个关键操作和一个可见后果。把借鉴拆成节奏、空间、风险和决策。用原创角色、美术、故事及关卡结构。先做到登场、行动、战斗、选择、结算、重来，再决定要扩多少房间。用试玩验证重复游玩的理由。

需要操作界面时使用 [工作台](../godot-studio/SKILL.md)。

## 可运行的起点

需要现成起点时用 [Lantern Pass](assets/lantern-pass/project.godot)。这是两场战斗和一次选门的微型样例，包含一个两阶段守卫，使用[原创美术](references/art.md)和实时绘制，角色和关卡独立于原游戏。只在新目录使用。将 S 设为本文件所在目录的绝对路径，命令运行于用户选定的工作区。GODOT 可指向实际的 Godot 4 程序。

```sh
python3 "$S/scripts/create_slice.py" ./lantern-pass
python3 "$S/../godot-release/scripts/godot_check.py" ./lantern-pass --mode test --script ./lantern-pass/tests/play.gd --expect "LANTERN_CHECK failures=0" --out ./first-check -- --sandbox
"$GODOT" --path ./lantern-pass
```

若目标目录已存在，先看内容。空目录也可改用其新子目录，避免覆盖。没有 Python 时可以把样例目录连同 art 和 tests 整体复制到新目录。只想了解结构时读 [模拟逻辑](assets/lantern-pass/loop.gd) 和 [输入驱动测试](assets/lantern-pass/tests/play.gd)。测试脚本不替代用户可玩的入口。

- 移动用 WASD 或方向键，J 脉冲，空格闪避，E 确认进门，P 暂停，R 重开。橙门让攻击变强，青门补充生命。可视化取帧用 [界面技能](../godot-presentation/SKILL.md)。
- 房间、装备、队伍成长、进度兼容和版本边界见 [关卡与存档](references/progression.md)。战斗手感、AI 或平衡专项读 [战斗技能](../godot-combat/SKILL.md)。
- 用户要试玩时长时，测开场到首次输入、首场、新机制、选择、首领和结算各用多久。另列跳过剧情的时长。先补有新决策的内容，别用等待或堆血量凑目标。

交付可打开的工程或已验证的可执行包，给一条最短操作路径、实测范围及已知限制。用户只要求设计时，不自行导出或发布。
