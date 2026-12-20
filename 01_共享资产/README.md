# Shared assets · 共用资产

The two release scenes are self-contained. Open either file in Blender 5.2 LTS, or use **File → Append → Collection** to bring selected collections into another scene. Retain parent objects, animation and constraints when moving a rig. The [inventory](blender-inventory.json) lists all 13 Blender files, embedded images and scene ranges.

两条片共用飞船场景和生物。实际模型、动作与材质保存在各集的 Blender 工程里。使用「文件 → 追加 → Collection」可以单独提取需要的集合。涉及运动的部件请一并检查父级、约束和动画。

| Scene · 工程 | Objects | Meshes | Materials | Actions | Packed images |
| --- | ---: | ---: | ---: | ---: | ---: |
| [FETCH_Release.blend](../02_短片/A_诱饵/project/FETCH_Release.blend) | 1,824 | 892 | 72 | 352 | 3 |
| [KEEP_IT_ON_Release.blend](../02_短片/D_灯别灭/project/KEEP_IT_ON_Release.blend) | 737 | 413 | 59 | 21 | 1 |

## Collection guide · 集合索引

| Element | Scene | Blender collection |
| --- | --- | --- |
| Camera · 第一人称摄影机 | Both | 00 • Lens |
| Corridor and crates · 岔口与货箱 | Both | 03 • Junction, 04 • Cargo |
| Environment · 舱道模块与积水 | FETCH | 02 • Modules, 12 • Wet surface / film |
| Glove · 手套 | Both | 07 • Gauntlet |
| Beacon · 声饵 | FETCH | 06 • Working gear / beacon 31 |
| Body · 四足全身 | FETCH | 10 • Eidolon / study A |
| Close-up · 正脸特写 | Both | 09 • Reverse reveal |
| Flashlight · 手电光源和灯筒 | KEEP IT ON | 13 • Night watch / single source, 16 • Inspector / F11 |
| Tail and claws · 尾部和爪子 | KEEP IT ON | 14 • Suture / caudal process, 15 • Suture / left manus |
| Set dressing · 门框与线缆 | KEEP IT ON | 17 • Redress / bulkhead and services |
| Face animation · 口部表演 | KEEP IT ON | 18 • Suture / deglutition |

The full-body and close-up creatures were built for different views. Check the back of the head, texture coverage and handoffs before moving far from the original camera. In FETCH, inspect frames 80, 89–90, 106, 184–190 and 220. In KEEP IT ON, check frames 23, 137 and 211.

全身与正面特写采用两套造型。若更换机位，请先检查背部的贴图覆盖和两个模型的切换。贴脸镜头含正面投射贴图。原画幅与原机位最接近成片。

## Sources · 参考与声音

- [拍摄参考、手套、短齿与甲壳设计](../02_短片/A_诱饵/分镜/V04_制作参考/) · [早期概念图](../02_短片/A_诱饵/分镜/)
- [FETCH 最终立体声混音](../02_短片/A_诱饵/edit/master01/FETCH_film_mix.wav) · [分轨与备选混音](../02_短片/A_诱饵/edit/)
- [KEEP IT ON 最终立体声混音](../02_短片/D_灯别灭/edit/KEEP_IT_ON.wav) · [8 组分轨](../02_短片/D_灯别灭/edit/stems/) · [源音效](../02_短片/D_灯别灭/edit/sources/)
- [原始帧、动作测试和试灯记录](../tools/DOWNLOADS.md) · [返回首页](../README.md)

