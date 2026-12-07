# box-pet

把人物或动物参考图做成可导入 BOX Motion 的 48×48 像素宠物。每次交付 Tall 和 Short 两版，各有待机、行走、睡觉和互动四组动画。

## 成品参考

| 体型 | 四动作图集 | 观察重点 |
| --- | --- | --- |
| Tall · 修长型 | [霜弦、芋团、银绒、灰帽、雨窗](assets/body-types/tall-examples.png) | 肩、腰胯和鞋之间有清楚的间距，手臂和腿较长。 |
| Short · 大头短身型 | [银花、金发猫耳少女、银绒、灰帽、雨窗](assets/body-types/short-examples.png) | 头部占比更大，肩腰靠近，腿脚短而集中。 |

图集每行是一个角色，四列依次是待机、行走、睡觉、互动。助手用原图确认角色的发型、服装、配饰和主色，再用同体型的成品参考核对比例、描边和色块。通过 48×48 待机帧的对照后，再制作该版的动作。[选图与验收标准](references/style-matching.md)

## 使用方法

1. 下载并解压 [box-pet-skill.zip](https://github.com/es4kir1n-sys/box-pet/raw/refs/heads/main/box-pet-skill.zip)，把里面的 `box-pet` 文件夹放进助手的技能目录。Codex 用户可放到 `~/.codex/skills/`。
2. 向支持 Agent Skills 的助手发送角色图，说“用 box-pet 把这张图做成像素宠物”。可以附上角色名。
3. 同一个角色文件夹里会收到 `角色名-tall.boxpet.zip` 和 `角色名-short.boxpet.zip`。在 BOX Motion 的「宠物 → 导入宠物文件」分别选择 ZIP，查看预览后点「上传并使用」。

打包脚本需要 Python 3.10+ 和 Pillow 10.1+。帧尺寸、透明度、行走朝向和验证命令见[动画包规格](references/pet-pack.md)。
