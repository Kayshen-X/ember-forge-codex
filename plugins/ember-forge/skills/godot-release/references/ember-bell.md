# 《余烬钟楼》案例索引

以下是制作插件时核对的 0.5.12 工程结构。仅当当前工程具备相应文件和约定时使用这些入口。不要要求新项目也使用这套目录、命名或数值。

| 玩家反馈 | 从哪里查 | 如何验 |
| --- | --- | --- |
| 两刀打死首领、闪避像没有 CD | game/src/rules.gd、player.gd、weapons.gd、techniques.gd、combat.gd | tests/duel.gd、techniques.gd，独立跑每种武器、鞋、怀表、暂停和换装 |
| 升级看不到变化、门难选 | arsenal.gd、doll.gd、mastery.gd、routes.gd、gateways.gd | tests/armory.gd、mastery.gd、portals.gd |
| 过场被跳过、存档少发或重复发奖励 | story.gd、tide.gd、saga.gd、cutscene.gd、run.gd | tests/story.gd、echoes.gd、chapters.gd |
| 视差漂移、射线不准、药瓶被遮、动作提示太挤 | scenery.gd、atmosphere.gd、encounter_ui.gd、action_bar.gd | tests/ambience.gd、signals.gd、flask_hud.gd、action_bar.gd、clarity.gd |
| 字符丢失、语言切换挤压 | game/i18n/*.po、game/fonts、game/src/localization.gd | tools/check_locales.py 后再跑 tests/locales.gd |
| 试玩和完整版混包 | game/export_presets.cfg、tools/export.sh、tools/bundle.py、tools/steam_depots.py | 读取实际预设和日志，检查进入章节及结算位置 |

从原工程根目录运行。S 指向 godot-release 技能目录。用新输出路径重复测试。

```sh
python3 "$S/scripts/godot_check.py" game --mode test --render --script tests/clarity.gd --expect "CLARITY checks=" --out ../reports/clarity -- --sandbox --campaign-test
python3 "$S/scripts/godot_check.py" game --mode test --expect "PASS EmberBell" --out ../reports/trial -- --validate --lang=zh_CN
python3 "$S/scripts/godot_check.py" game --mode test --expect "PASS STORY" --out ../reports/story -- --validate --lang=zh_CN --campaign-test
```

自动验证的入口是 game/src/main.gd 和 validation.gd，--sandbox 与 --campaign-test 均为这个项目自定义的参数。当前试玩导出有 trial 特性，故事版为 saga。战斗验证用正常输入，剧情耗时另算。比较纯 UI 更新时，固定输入和种子再检查 RUN seed、METRICS 和 rooms 三行。若驱动、时间步、语言或内容发生变化，改用分层样本。不可把同一机器加载三种资源包写成三台设备测试。
