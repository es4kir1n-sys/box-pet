# Box-pet 精灵包

输入帧为逐帧的 RGBA PNG。完整帧统一为 48×48，透明度为 0 或 255，外侧一圈留透明。`ground` 是每个帧共同的地面锚点 `[x, y]`，坐标原点在左上，默认建议 `[24, 43]`。绘制时把站立与行走的支撑脚贴在该水平线附近，睡姿贴地。场景负责移动角色锚点。行走帧保留原地循环。

清单和帧放在同一目录或其子目录。四组分别用 `idle`、`walk`、`sleep` 和 `interact`，每组 2–12 帧，每帧 30–2000 毫秒且为 10 的倍数。`interact` 播完后回待机。行走原图朝屏幕左边填 `left`，朝右填 `right`。盒子向相反方向移动时镜像这组帧。其他动作可用 `front` 固定朝向。外轮廓用深色像素直接邻接透明像素，保留头发、衣服内部的浅色和纯白高光。

```json
{
  "id": "example-pet",
  "name": "示例宠物",
  "ground": [24, 43],
  "animations": {
    "idle": {"facing": "front", "frames": [["idle0.png", 900], ["idle1.png", 100]]},
    "walk": {"facing": "right", "frames": [["walk0.png", 150], ["walk1.png", 150]]},
    "sleep": {"facing": "front", "frames": [["sleep0.png", 800], ["sleep1.png", 800]]},
    "interact": {"facing": "front", "frames": [["hello0.png", 160], ["hello1.png", 180]]}
  }
}
```

需要 Python 3.10+ 和 Pillow 10.1+。使用输出不存在的路径。

```text
python scripts/pack_pet.py build path/to/frames.json path/to/pet-output
python scripts/pack_pet.py verify path/to/pet-output/pet.boxpet.zip
```

输出 `pet.boxpet.zip` 内含 `atlas.png` 和 `pet.json`。图集每行一个动作，每格 48×48，矩形为 `[x, y, width, height]`。元数据含格式版本、落点、播放方式、方向及每帧毫秒数。GIF 用于预览，图集 PNG 提供保真的透明像素。`overview.gif` 由四组动作的时序合成，互动结束回待机再预览下一次触发。

这是 Box-pet 开发用的精灵包，现有 BOX Motion 的 A 页 `USERGIF.PAK` 使用不同的播放协议。
