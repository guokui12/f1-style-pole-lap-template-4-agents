# F1 Style Pole Lap Template 4 Agents

**An agent-ready video editing template for F1-style pole laps using karting onboard footage.** Cut from a driver title card to a full flying lap, with a live lap clock, three sector splits, and a finish result. Render 1080p at 50 fps with a separate ASS overlay for further editing.

This is an independent, unofficial project. The bundled demo uses an original simulated track, graphics, and a synthesized soundtrack.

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

## License

The code, docs, and original demo assets are available under the [MIT License](LICENSE). The bundled Chakra Petch fonts retain their [SIL Open Font License 1.1](fonts/OFL.txt).
