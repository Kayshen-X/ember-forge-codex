---
name: godot-presentation
description: 在 Godot 2D 游戏里根据截图、录屏或试玩反馈打磨 HUD、血条、换装、打击感、攻击预警、视差、动态插画或音频。适合“这里有点挤”“这个不好看”“背景也动起来”，保留实际判定与操作。
---

# 先还原截图里的那一帧

**[视觉交付标准](../godot-presentation/references/quality.md)**　先根据玩家需要辨认的内容确定视觉层级，做完必须在实际帧上查看最小窗口、常用桌面和最拥挤状态。发现遮挡或占位就修正复拍。

先说清玩家在这张图上应该第一眼看到什么。找实际调用入口、层次、分辨率、镜头、动画帧、当前装备与输入设备。截图用于定位，改工程的绘制、布局或导入资源。若只要设计建议，给出可执行的具体修改。

用相同画面比较前后。至少检查最拥挤的有效状态和空闲状态。动效还应查看出招前、锁定、命中和结束，确认角色没有被前景遮住。改动交互时测试可点区域和取消路径。仅改表现时可将同种子房间耗时、受伤和结算同改前逐项对比。

- [画面与交互](references/readability.md) 提供底栏遮挡、预警范围、换装、动作、视差、音乐和实录的具体做法。
- [取帧脚本](scripts/capture.gd) 可打开主场景，等指定帧数后保存真实视口。未知工程先检查启动副作用。常规截图无需游戏内适配器。要复现特定状态，用工程原有测试场景，或按下方约定提供专门取景入口。

S 表示本文件所在目录。以下为随插件样例的首领预警镜头。要截取其他工程的正常入口，换项目路径，移除样例专用的 --sandbox 和 --ef-case。输出目录必须是新目录。

```sh
python3 "$S/../godot-release/scripts/godot_check.py" ./lantern-pass --mode capture --script "$S/scripts/capture.gd" --frames 5 --resolution 960x540 --out ./shots/keeper -- --sandbox --ef-case=keeper
```

样例支持 opening、warning、gate、keeper、cooldown、edge、paused、lost、won 九个镜头。想在界面里切换截图和验收意见时，使用[工作台](../godot-studio/SKILL.md)。定制场景的根节点可实现 ef_preview(case_id)，仅在测试参数存在时设定固定状态，成功返回 true。它只能用于视觉检查。常规画面若在启动后依赖摄像机、视频解码或菜单事件，使用真实输入到达目标并等待画面稳定。检查 frames/frame.png 的内容与实际尺寸，避免用一张黑帧、加载页或任意首屏充当验收。
