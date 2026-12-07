# F1 Style Pole Lap Template 4 Agents

**An agent-ready video editing template for F1-style pole laps using karting onboard footage.** Cut from a driver title card to a full flying lap, with a live lap clock, three sector splits, and a finish result. Render 1080p at 50 fps with a separate ASS overlay for further editing.

This is an independent, unofficial project.

## 复刻 GuoKui 的飞行圈

![GuoKui 的飞行圈预览，包含车手片头、车载视角和 S1 分段计时](reference/guokui-preview.gif)

[观看完整车载成片 · 62.3 MB](reference/guokui-fastest-recorded-lap.mp4)

样片来自杭州奥赛新天地店，01 号车，录像估算圈速约 **37.8 秒**。原复用包中的 **37.656 秒**是另一圈的场馆记录。

克隆本仓库后，确保可以运行 Python 3 和带 `libass`、`libx264` 的 FFmpeg，然后在仓库目录运行：

```sh
python render.py reproduce.json
```

片源、片头、配乐和三段计时图层均已随仓库提供。生成文件为 `exports/guokui-reproduction.mp4` 和同名 ASS。复刻版使用随包的 Chakra Petch 字体，并沿用原成片的计时图层与音乐起点。更多素材和时间点见[原复用包使用教程](复用包使用教程.md)。

包内保留原示例音乐、片头及标识。使用自己的素材制作或发布时，可按下方步骤替换。

[Watch the 22-second demo](reference/demo-preview.mp4)

## Run the demo

Install Python 3 and FFmpeg with the `libass` and `libx264` features. From the repository directory:

```sh
python render.py demo.json
```

This writes `exports/demo.mp4` and `exports/demo.ass`. Use `python3` if that is how Python is installed. If FFmpeg is outside your PATH, supply its executable with `--ffmpeg`.

## 用自己的车载剪辑

1. 把车载原片、横屏片头和可使用的音乐放进 `inputs/`，或在配置中填写现有文件路径。路径相对于配置文件，也可以用绝对路径。
2. 复制 `config.example.json` 为 `config.json`。在 `hud` 里写车手名、车号、圈次、场馆和城市。在 `timing` 里填原片内四个时间点，依次为起跑过线、S1 结束、S2 结束和冲线。S1 和 S2 可选固定赛道地标。保留冲线后至少 2 秒原片。
3. 运行 `python render.py config.json`。如果只想保留车载原声，将 `music` 设为 `null`。
4. 抽看进圈、S1、S2、冲线和最终成绩。默认 HUD 从画面时刻计算，使用 `EST.`。场馆记录可用于确认是哪一圈，或在自制片头上显示官方成绩。

## 用 Codex 找圈

填写 [剪辑资料模板](我的剪辑资料_填写模板.md)，优先提供**场地记录的个人最快圈速、对应的当地日期和时间、时区、车号和场次**。有计时单或 App 截图的话，附上最快圈前后 2–3 圈，方便对照场地钟和相机钟。把填写后的副本放进 `inputs/` 或 `private/`。

> 请阅读本仓库的 README 和我的剪辑资料。先用场地圈速、当地日期和时间、车号、场次及相邻圈，在我指定的录像目录中核对同一圈的两次过线。请先告诉我最快圈的车载是否完整，并列出备选完整圈的原片文件名、时间区间和车载估算圈速，等我选圈。再用我提供的片头、显示名、场馆和音乐剪一个 F1-style pole lap 飞行圈。每段结束时显示该段用时，随后恢复累计圈表，冲线后先显示 S3 再显示全圈。验收四个计时点和音画节奏。

## Repository topics

`f1-style` · `pole-lap` · `flying-lap` · `video-editing` · `ai-agents` · `codex` · `karting` · `onboard-video` · `sector-timing` · `ffmpeg`
