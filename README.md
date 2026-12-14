# 电影级光影设计 · Cinematic Lighting

从剧本定全片影调，给每场戏找光源，或给原视频换一套光。支持中文创作指令、写实与漫剧分镜、参考图拆解和多方案对比。

[下载 v1.0.0 安装包](https://github.com/XianlinLu/cinematic-lighting/releases/download/v1.0.0/cinematic-lighting.zip) · [查看 Skill](skills/cinematic-lighting/SKILL.md) · [按光型选方案](skills/cinematic-lighting/references/styles.md) · [原片改光示例](skills/cinematic-lighting/references/relight.md)

## 先试一场戏

> 用 $cinematic-lighting 给这场写实竖屏戏做三条可灵分镜。售票亭东窗透入冷天光，西端暖桌灯亮着。女儿坐北朝南，父亲坐南朝北。先拍女儿收票，反打父亲看着她关灯，再切回来。写清每个镜头的光线变化，别改台词。

| 镜头 | 拍摄方向 | 检查哪一处 |
|---|---|---|
| 收票 | 朝北 | 窗在画面右侧，票入暖区，纸面回光落到下唇 |
| 反打 | 朝南 | 窗在画面左侧，开关响起时，铜座和纸上的暖反光一起消失 |
| 切回 | 朝北 | 窗回到画面右侧，桌灯保持熄灭，不能自动补亮 |

[全片设计示例](skills/cinematic-lighting/references/story.md) 展示从人物关系到分场表的完整推导。[可运行的分镜输入](skills/cinematic-lighting/assets/ferry.json) 将光源固定在空间里，把开关状态交给下一镜。

## 24 种光影怎么选

同一白模、同一机位。先比较 03、04、07 的鼻影，再比较 08、11、12 的人物边缘。14 的柔光改变阴影边缘，24 的柔焦扩散让亮缘泛开。

![24 种光影白模对照图](skills/cinematic-lighting/assets/lighting-atlas.jpg)

## 安装与使用

下载上方 Release 中的 **cinematic-lighting.zip**。解压后得到一个名为 `cinematic-lighting` 的文件夹，里面直接可见 `SKILL.md`。保留 `references`、`assets` 与其他子目录。

- **Codex**　将完整文件夹放到 `~/.codex/skills/`，在新会话里用 `$cinematic-lighting` 调用。也可以让 Codex 从本仓库的 `skills/cinematic-lighting` 安装。
- **支持导入 Skill 的画布**　上传解压后的 Skill 文件夹，选择剧本、定妆图或原片后说明任务。若平台只接收文本，可直接取用生成的每镜完整提示词。
- **本地分镜表**　可选的 Python 3 工具只用标准库。进入 Skill 文件夹后运行 `python3 scripts/assemble.py assets/ferry.json`。见 [字段与校验范围](skills/cinematic-lighting/references/continuity.md)。

### 常用请求

**从剧本开始**

> 用 $cinematic-lighting 读所选剧本。先定全片基调、参考电影、主辅色和画面质感，再按原场号列光源方向、软硬、颜色、明暗与变化。给主要人物各定一个反复出现的用光特征。只给方案。

**给同一段视频做五版**

> 用 $cinematic-lighting 看这段口播。先指出原光和遮挡问题，再给五个光位或明暗结构不同的方案，每个附修改句，推荐最适合最后一句台词的版本。保留身份、动作、口型、镜头、原声和背景，不要添加灯具。

**只做匹配调色**

> 用 $cinematic-lighting 让镜头 B 的背景接近 A 的青灰，保留本来的影子、肤色、玻璃反射、亮度起伏与颗粒。只交一条操作指令。

## 深入使用

[52 项技法](skills/cinematic-lighting/references/techniques.md) · [形体与材质](skills/cinematic-lighting/references/form.md) · [23 部参考电影与 11 种题材](skills/cinematic-lighting/references/grade.md) · [镜头和模型写法](skills/cinematic-lighting/references/shots.md) · [剪辑与交付检查](skills/cinematic-lighting/references/review.md)

Skill 提供创作规则、视觉参照和分镜组装工具。实际读取画布、出图、视频编辑与渲染依赖所用平台的能力。可灵、Seedance、万相等用作提示词写法示例。脚本只处理结构化文本，不传输素材或调用生成服务。

## 参考与致谢

学习参考了酷兔 AIGC 的 [24 种 AI 光影风格教程](https://xhslink.cn/o/8krmtqAy9Np)、配套操作文档和 cinematic-lighting 示例。此版本独立编写了使用指令、案例和工具，按教程顺序整理 24 个入口，保留 L01–L52 技法编号便于对照。图谱由程序渲染白模制作，未收录原附件、平台截图或电影画面。
