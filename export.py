from movie import *

name = "The-Last-Drop-Bottle-Redesign.mp4"
subprocess.run(
    [
        ff,
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-i",
        "animation.mp4",
        "-i",
        "ketchup.wav",
        "-map",
        "0:v",
        "-map",
        "1:a",
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-b:a",
        "224k",
        "-movflags",
        "+faststart",
        "-metadata",
        "title=The Last Drop | Why ketchup splatters",
        "-metadata",
        "comment=Original independent model, inspired by Cuttle and MacMinn, PRL 130, 114001 (2023). Simulated outlet speeds. Spray is illustrative.",
        name,
    ],
    check=True,
)
v = cv2.VideoCapture(name)
print(Path(name).stat().st_size, flush=True)
assert tuple(int(v.get(i)) for i in (3, 4, 5, 7)) == (1920, 1080, 30, 1500)
ts = [
    0.02,
    2.65,
    6.28,
    9.32,
    14.1,
    19.52,
    20.64,
    22.89,
    24.87,
    27.10,
    29.26,
    30.49,
    31.53,
    33.29,
    35.29,
    36.46,
    37.81,
    38.97,
    40.32,
    41.88,
    44.13,
    46.29,
    47.82,
    49.91,
]
sheet = Image.new("RGB", (3 * 512, 8 * 288))
for i in range(1500):
    ok, bgr = v.read()
    assert ok and bgr[::18, ::18].std() > 15
    if i in [round(30 * t) for t in ts]:
        j = [round(30 * t) for t in ts].index(i)
        sheet.paste(
            Image.fromarray(
                cv2.cvtColor(
                    cv2.resize(bgr, (512, 288), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB
                )
            ),
            (512 * (j % 3), 288 * (j // 3)),
        )
    if i == 696:
        cv2.imwrite("Cover.jpg", bgr, [cv2.IMWRITE_JPEG_QUALITY, 97])
    if i == 1315:
        cv2.imwrite("Results.jpg", bgr, [cv2.IMWRITE_JPEG_QUALITY, 97])
v.release()
sheet.save("Review.jpg", quality=94)
subprocess.run(
    [
        ff,
        "-loglevel",
        "error",
        "-y",
        "-ss",
        "20.5",
        "-i",
        "animation.mp4",
        "-ss",
        "20.5",
        "-i",
        "ketchup.wav",
        "-map",
        "0:v",
        "-map",
        "1:a",
        "-t",
        "29.5",
        "-af",
        "afade=t=in:d=0.02,afade=t=out:st=29.32:d=0.18",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "14",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "224k",
        "-movflags",
        "+faststart",
        "Redesign-Only.mp4",
    ],
    check=True,
)
clip = cv2.VideoCapture("Redesign-Only.mp4")
assert clip.get(7) == 885 and clip.get(5) == 30
for _ in range(885):
    assert clip.grab()
clip.release()
subprocess.run(
    [
        ff,
        "-hide_banner",
        "-nostats",
        "-i",
        name,
        "-af",
        "ebur128=peak=true:framelog=verbose",
        "-vn",
        "-f",
        "null",
        "-",
    ],
    check=True,
)
