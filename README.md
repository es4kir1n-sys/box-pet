# box-pet

将人物或动物参考图制作成可导入 BOX Motion 的 48×48 像素宠物。每个宠物都有待机、行走、睡觉、互动四组动画。

![金发猫耳少女、银花、芋团和霜弦的四动作对照](assets/style-reference.png)

从上到下依次为金发猫耳少女、银花、芋团、霜弦。人形可以选两种体型，四组动作沿用定妆时选定的比例。

| 体型 | 站姿参考 | 观察重点 |
| --- | --- | --- |
| 修长型 | [霜弦](assets/body-types/slender-frost.png)、[芋团](assets/body-types/slender-taro.png) | 肩、腰胯和鞋之间留有空间，手臂与腿较长。 |
| 大头短身型 | [银花](assets/body-types/compact-silver.png)、[金发猫耳少女](assets/body-types/compact-golden.png) | 头部占比大，肩腰靠近，腿脚短。 |

例如可以说“用 box-pet 画这个角色，选芋团那组的修长型”。人物的发型、服装和配饰以你提供的原图为准。

## 使用方法

1. 下载并解压 [box-pet-skill.zip](https://github.com/es4kir1n-sys/box-pet/raw/refs/heads/main/box-pet-skill.zip)，将里面的 box-pet 文件夹放进助手的技能目录。Codex 用户可放到 ~/.codex/skills/ 下。
2. 向支持 Agent Skills 的助手发送角色图，并告诉它“用 box-pet 把这张图做成像素宠物”。
   助手会先做一张透明待机帧，与用户原图核对角色特征，再与样例核对画风。想先亲自选样，可以加一句“先给我看原图和定妆帧的对照，确认后再做动作”。
3. 在 BOX Motion 的「宠物 → 导入宠物文件」选择助手交付的 .boxpet.zip。预览四组动作后，点「上传并使用」。

打包脚本需要 Python 3.10+ 和 Pillow 10.1+。帧尺寸、透明度、行走朝向和验证命令见[动画包规格](references/pet-pack.md)。
