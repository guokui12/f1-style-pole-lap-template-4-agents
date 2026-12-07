import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
ASS_HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Arial,24,&H00FFFFFF,&H00000000,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

def ass_time(value):
    ticks = round(value * 100)
    return f"{ticks // 360000}:{ticks // 6000 % 60:02}:{ticks // 100 % 60:02}.{ticks % 100:02}"

def ass_color(value):
    return value[4:6] + value[2:4] + value[:2]

def lap_clock(value):
    ticks = round(value * 10)
    return f"{ticks//600}:{(ticks%600)/10:04.1f}" if ticks >= 600 else f"{ticks/10:.1f}"

def make_hud(ident, timeline):
    lead, elapsed, boundaries, driving = timeline
    green, paper, muted = "70D267", "FAFAFC", "D9D9E1"
    events = []
    regular, bold = ident["font_regular"], ident["font_bold"]

    def event(layer, start, end, tags, text):
        if round(end * 100) > round(start * 100):
            events.append(f"Dialogue: {layer},{ass_time(start)},{ass_time(end)},Default,,0,0,0,,{{{tags}}}{text}")

    def box(layer, start, end, x, y, width, height, fill, fx=""):
        event(layer, start, end, rf"\an7\pos({x},{y})\c&H{ass_color(fill)}&{fx}\p1",
              f"m 0 0 l {width} 0 {width} {height} 0 {height}")

    def label(start, end, x, y, message, size, fill=paper, heavy=False, align=7, fx=""):
        family = bold if heavy else regular
        event(7, start, end, rf"\an{align}\pos({x},{y})\fn{family}\fs{size}"
              rf"\c&H{ass_color(fill)}&\b{int(heavy)}{fx}", message)

    finish = boundaries[-1]
    panel_x, panel_y = 150, 904
    box(1, 0, driving, panel_x, panel_y, 372, 126, "181822")
    box(2, 0, driving, panel_x, panel_y, 372, 39, "14141D")
    box(3, 0, driving, panel_x, panel_y + 38, 372, 3, "5789CD")
    box(3, 0, driving, panel_x, panel_y + 120, 372, 4, paper)
    box(3, 0, driving, panel_x, panel_y + 125, 372, 2, "111119")
    label(0, driving, panel_x + 16, panel_y + 9, ident["kart"], 20, muted)
    event(4, 0, driving, rf"\an7\pos({panel_x+52},{panel_y+14})\c&H556FED&\p1", "m 5 0 l 28 0 23 12 0 12")
    event(5, 0, driving, rf"\an7\pos({panel_x+59},{panel_y+19})\c&H5BBAF4&\p1", "m 4 0 l 23 0 19 8 0 8")
    label(0, driving, panel_x + 101, panel_y + 7, ident["driver"], 25, heavy=True)
    label(0, driving, panel_x + 348, panel_y + 8, "L" + ident["lap"], 22, "F13B50", True, align=8)

    previous = lead
    holds = []
    for index, threshold in enumerate(boundaries):
        end = min(threshold + 1.82, boundaries[index+1]) if index < 2 else threshold + 1.80
        holds.append((threshold, end))
        cell_x = panel_x + index * 124
        name = f"S{index+1}"
        label(0, threshold, cell_x + 62, panel_y + 98, name, 14, muted, True, align=8)
        label(threshold, end, cell_x + 62, panel_y + 97, f"SECTOR {index+1}", 13, green, True, align=8)
        label(end, driving, cell_x + 62, panel_y + 98, name, 14, green, True, align=8)
        box(4, threshold, driving, cell_x, panel_y + 120, 124, 4, green)
        label(threshold, end - .08, panel_x + 50, panel_y + 50, f"{threshold-previous:.2f}", 36, green, True)
        label(threshold, end - .08, panel_x + 345, panel_y + 59, "EST.", 14, muted, align=8)
        previous = threshold

    label(0, lead, panel_x + 50, panel_y + 51, "0.0", 36, heavy=True)
    for tick in range(int(elapsed * 10) + 1):
        time = tick / 10
        start, end = lead + time, min(lead + time + .10, finish)
        for split, resume in holds[:2]:
            if split <= start < resume:
                start = resume
            elif start < split < end:
                end = split
        label(start, end, panel_x + 50, panel_y + 51, lap_clock(time), 36, heavy=True)

    final_display = holds[-1][1] + .12
    label(final_display, driving, panel_x + 50, panel_y + 50, lap_clock(elapsed), 36, heavy=True)
    label(final_display, driving, panel_x + 345, panel_y + 59, "EST.", 14, muted, align=8)
    label(0, driving, 147, 56, ident["venue"], 35, heavy=True, fx=r"\i1\shad1\4c&H131315&")
    label(0, driving, 150, 99, "ONBOARD", 15, fx=r"\fsp2.1\shad1\4c&H131315&")
    badge_start, badge_end = .78, 4.78
    place = ident["location"]
    label(0, badge_start, 1842, 63, place, 18, align=9, fx=r"\shad1\4c&H131315&")
    label(badge_end, driving, 1842, 63, place, 18, align=9, fx=r"\shad1\4c&H131315&")
    fade = r"\fad(170,220)"
    event(4, badge_start, badge_end, r"\an7\pos(1510,45)\c&H47D7F9&" + fade + r"\p1", "m 15 0 l 332 0 332 98 0 98")
    label(badge_start, badge_end, 1540, 62, ident["venue"], 29, "28212E", True, fx=fade)
    label(badge_start, badge_end, 1542, 106, place, 15, "28212E", fx=fade)
    return ASS_HEADER + "\n".join(events) + "\n"

def probe(ffmpeg, path, kind):
    p = subprocess.run([ffmpeg, "-hide_banner", "-nostdin", "-i", str(path)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if not re.search(rf"Stream #\d+:\d+.*?{kind}:", p.stderr):
        raise ValueError(f"No {kind.lower()} stream: {path}")
    duration = re.search(r"Duration: (\d+):(\d+):([\d.]+)", p.stderr)
    seconds = None
    if duration:
        hours, minutes, secs = map(float, duration.groups())
        seconds = hours * 3600 + minutes * 60 + secs
    return seconds, bool(re.search(r"Stream #\d+:\d+.*?Audio:", p.stderr))

def render(config_path, ffmpeg_arg):
    config_path = config_path.resolve()
    config = json.loads(config_path.read_text(encoding="utf-8-sig"))
    exe = shutil.which(ffmpeg_arg)
    if not exe:
        raise ValueError("FFmpeg not found. Put ffmpeg on PATH or pass --ffmpeg /path/to/ffmpeg.")
    exe = str(Path(exe).resolve())
    source, cover, output = ((config_path.parent / config[key]).resolve()
                             for key in ("source_video", "cover_image", "output"))
    music_file = config.get("music")
    music = (config_path.parent / music_file).resolve() if music_file else None
    for path in (source, cover, music):
        if path is None:
            continue
        if not path.is_file():
            raise ValueError(f"File not found: {path}")
    for existing in (output,output.with_suffix(".ass")):
        if existing.exists():
            raise ValueError(f"Output already exists: {existing}")

    timing = config["timing"]
    marks = tuple(round(float(timing[key]), 2) for key in ("lap_start","s1_end","s2_end","lap_end"))
    if not 0 <= marks[0] < marks[1] < marks[2] < marks[3]:
        raise ValueError("Timing order must be lap_start < s1_end < s2_end < lap_end.")
    edit = config["edit"]
    intro = round(float(edit["intro_seconds"]), 2)
    lead = round(min(marks[0], float(edit["lead_in_seconds"])), 2)
    tail = round(float(edit["post_roll_seconds"]), 2)
    delay = float(edit["music_delay_seconds"])
    music_start = float(edit["music_start_seconds"])
    if not (0.7 <= intro <= 10 and lead >= 0 and tail >= 2.0 and delay >= 0 and music_start >= 0):
        raise ValueError("Check intro, approach, post-roll, and music offsets in the config.")
    ident = config["hud"]
    for key, value in ident.items():
        if not isinstance(value,str) or not value.strip() or any(c in value for c in "{}\r\n\\"):
            raise ValueError(f"Invalid HUD entry: {key}")
    duration, has_engine = probe(exe,source,"Video")
    if music:
        probe(exe, music, "Audio")
    if duration is not None and marks[-1] + tail > duration + .021:
        raise ValueError("Source ends before lap_end plus post-roll. Reduce post_roll_seconds or use a longer source.")

    length = round(marks[-1] - marks[0],2)
    boundaries = tuple(round(lead + t - marks[0],2) for t in marks[1:])
    drive = round(lead + length + tail,2)
    total = round(intro + drive,2)
    music_len = round(total - delay,2)
    if music and music_len <= .2:
        raise ValueError("Music delay leaves no audible music in the export.")
    body = make_hud(ident, (lead, length, boundaries, drive))
    if config.get("hud_ass"):
        body = (config_path.parent / config["hud_ass"]).read_text(encoding="utf-8-sig")
    image = (
        "scale=1920:1080:force_original_aspect_ratio=decrease:force_divisible_by=2:"
        "out_color_matrix=bt709:out_range=tv,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,"
        "setsar=1,format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709"
    )
    onboard = (
        "scale=1920:1080:force_original_aspect_ratio=increase:force_divisible_by=2,"
        "crop=1920:1080:(iw-ow)/2:(ih-oh)*0.7167,setsar=1,format=yuv420p,fps=50"
    )
    vgraph = (
        f"[0:v]{image},trim=duration={intro:.2f},setpts=PTS-STARTPTS,"
        f"fade=t=in:d=0.24,fade=t=out:st={intro-.48:.2f}:d=0.34[cover];"
        f"[1:v:0]{onboard},trim=duration={drive:.2f},setpts=PTS-STARTPTS,"
        "ass=hud.ass:fontsdir=fonts,fade=t=in:d=0.10[flight];"
        "[cover][flight]concat=n=2:v=1:a=0[v]"
    )
    if has_engine:
        engine = (
            f"[1:a:0]atrim=duration={drive:.2f},asetpts=PTS-STARTPTS,highpass=f=45,"
            f"volume={float(edit['engine_gain_db']):.2f}dB,afade=t=in:d=0.22,"
            f"afade=t=out:st={drive-.35:.2f}:d=0.35,adelay={round(intro*1000)}:all=1[engine]"
        )
    else:
        engine = f"anullsrc=r=48000:cl=stereo:d={total:.2f}[engine]"
    music_input = []
    limiter = "alimiter=limit=0.89:level=false:latency=true[a]"
    sound = f"{engine};[engine]apad,{limiter}"
    if music:
        music_input = ["-ss", f"{music_start:.2f}", "-i", str(music)]
        fade = min(1.36, music_len / 2)
        sound = (
            f"{engine};[2:a:0]asetpts=PTS-STARTPTS,aresample=48000,apad,atrim=duration={music_len:.2f},"
            f"volume={float(edit['music_gain_db']):.2f}dB,afade=t=in:d=0.10,"
            f"afade=t=out:st={music_len-fade:.2f}:d={fade:.2f},adelay={round(delay*1000)}:all=1[music];"
            f"[engine][music]amix=inputs=2:duration=longest:normalize=0,{limiter}"
        )

    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="kart_edit_") as temp:
        temp = Path(temp)
        (temp / "hud.ass").write_text(body,encoding="utf-8")
        shutil.copytree(ROOT / "fonts", temp/"fonts", ignore=shutil.ignore_patterns("*.txt"))
        draft = temp / "result.mp4"
        subprocess.run([exe, "-hide_banner","-loglevel","warning","-stats","-xerror","-nostdin","-n",
                        "-framerate","50","-loop","1","-i",str(cover),
                        "-ss",f"{marks[0]-lead:.2f}","-i",str(source),
                        *music_input,
                        "-filter_complex_threads","4","-filter_complex",vgraph+";"+sound,
                        "-map","[v]","-map","[a]","-t",f"{total:.2f}","-r","50",
                        "-c:v","libx264","-preset","veryfast","-crf","19","-threads:v","8",
                        "-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709",
                        "-c:a","aac","-b:a","256k","-map_metadata","-1",
                        "-movflags","+faststart",str(draft)],
                       cwd=temp,check=True)
        shutil.copyfile(draft,output)
    output.with_suffix(".ass").write_text(body,encoding="utf-8")
    print(f"Exported {total:.2f}s to {output}")

def main():
    parser = argparse.ArgumentParser(description="Render an onboard kart lap from a JSON timeline.")
    parser.add_argument("config",type=Path,help="JSON config copied from config.example.json")
    parser.add_argument("--ffmpeg",default="ffmpeg",help="FFmpeg executable or path")
    args = parser.parse_args()
    try:
        render(args.config,args.ffmpeg)
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        parser.exit(1,f"Error: {error}\n")

if __name__ == "__main__":
    main()
