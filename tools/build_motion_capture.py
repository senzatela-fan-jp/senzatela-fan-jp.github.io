"""
投球モーションの実測データ（モーションキャプチャ）を、サイトで使う形に変換する。

元データ：Driveline Baseball「The OpenBiomechanics Project」の野球投球データ
  https://github.com/drivelineresearch/openbiomechanics
  データのライセンス：CC BY-NC-SA 4.0（https://creativecommons.org/licenses/by-nc-sa/4.0/）
  関節中心の座標（landmarks）は GitHub Releases の dataset-v1 にある pitching_landmarks.zip に入っている。

使い方：
  1. pitching_landmarks.zip をダウンロードして展開し、landmarks.csv を用意する
     （約110MBあるのでリポジトリには入れない）
  2. python3 tools/build_motion_capture.py path/to/landmarks.csv path/to/metadata.csv path/to/poi_metrics.csv
  3. data/motion-capture.js ができる（このファイルも CC BY-NC-SA 4.0）

センザテーラ投手本人の計測データではない。身長が同じ（185cm）で腕の角度が近い、
マイナーリーグの右投手の1球（4シーム）を使い、サイト側（assets/motion.js）で
Baseball Savant の実測リリース位置に合わせて位置と腕の向きを調整する。
"""
import csv
import json
import math
import sys

PITCH = "3228_2"          # 使う1球（session_pitch）
M2FT = 3.28084

# 関節の名前（landmarks.csv の列名の頭）→ サイトでの名前
JOINTS = [
    ("rear_ankle_jc", "ankT"), ("rear_knee_jc", "kneeT"), ("rear_hip", "hipT"),
    ("lead_ankle_jc", "ankG"), ("lead_knee_jc", "kneeG"), ("lead_hip", "hipG"),
    ("shoulder_jc", "S"), ("elbow_jc", "elbT"), ("wrist_jc", "wrT"), ("hand_jc", "handT"),
    ("glove_shoulder_jc", "G"), ("glove_elbow_jc", "elbG"), ("glove_wrist_jc", "wrG"), ("glove_hand_jc", "handG"),
    ("thorax_prox", "thP"), ("thorax_dist", "thD"),
]


def to_site(r, name):
    # 元データ：x＝本塁方向、y＝一塁側、z＝上（メートル）
    # サイト　：x＝一塁側（捕手から見て右）、y＝本塁方向、z＝上（フィート）
    x, y, z = (float(r[name + "_" + a]) for a in "xyz")
    return [y * M2FT, x * M2FT, z * M2FT]


def main(lm_path, meta_path, poi_path):
    rows = []
    with open(lm_path, newline="") as f:
        for r in csv.DictReader(f):
            if r["session_pitch"] == PITCH:
                rows.append(r)
    if not rows:
        sys.exit("pitch %s not found" % PITCH)
    meta = next(r for r in csv.DictReader(open(meta_path, newline="")) if r["session_pitch"] == PITCH)
    poi = next(r for r in csv.DictReader(open(poi_path, newline="")) if r["session_pitch"] == PITCH)
    ev = {k: float(rows[0][k]) for k in ("pkh_time", "fp_10_time", "fp_100_time", "MER_time", "BR_time", "MIR_time")}

    # 速い動きのところ（最大外旋の少し前〜最大内旋の少し後）は 360Hz のまま、ほかは 120Hz に間引く
    fast0, fast1 = ev["MER_time"] - 0.04, ev["MIR_time"] + 0.04
    keep = []
    for i, r in enumerate(rows):
        t = float(r["time"])
        if fast0 <= t <= fast1 or i % 3 == 0 or i == len(rows) - 1:
            keep.append(r)

    times = [round(float(r["time"]), 4) for r in keep]
    frames = []
    for r in keep:
        fr = []
        for src, _ in JOINTS:
            fr.extend(round(v, 3) for v in to_site(r, src))
        frames.append(fr)

    # 手がグラブから離れる時刻（ボールを見せ始める）
    sep = None
    for r in rows:
        t = float(r["time"])
        if t < ev["pkh_time"]:
            continue
        h, g = to_site(r, "hand_jc"), to_site(r, "glove_hand_jc")
        if math.dist(h, g) > 1.3:
            sep = t
            break

    out = {
        "source": "Driveline Baseball, The OpenBiomechanics Project",
        "sourceUrl": "https://github.com/drivelineresearch/openbiomechanics",
        "license": "CC BY-NC-SA 4.0",
        "licenseUrl": "https://creativecommons.org/licenses/by-nc-sa/4.0/",
        "pitch": {
            "level": meta["playing_level"], "heightCm": round(float(meta["session_height_m"]) * 100),
            "throws": poi["p_throws"], "pitchType": "FF", "speedMph": float(meta["pitch_speed_mph"]),
            "armSlot": round(float(poi["arm_slot"]), 1),
        },
        "joints": [j for _, j in JOINTS],
        "events": {"legLift": ev["pkh_time"], "handBreak": sep, "footContact": ev["fp_10_time"],
                   "footPlant": ev["fp_100_time"], "mer": ev["MER_time"], "release": ev["BR_time"], "mir": ev["MIR_time"]},
        "t": times,
        "frames": frames,
    }
    head = ("/*\n * 投球モーションの実測データ（関節中心の座標、単位フィート）\n"
            " * 出典：Driveline Baseball「The OpenBiomechanics Project」https://github.com/drivelineresearch/openbiomechanics\n"
            " * ライセンス：CC BY-NC-SA 4.0 https://creativecommons.org/licenses/by-nc-sa/4.0/\n"
            " * 変更点：1球分を取り出し、座標の向きと単位をサイト用に変え、一部のコマを間引いた。\n"
            " * センザテーラ投手本人のデータではありません（同じ身長の別の右投手）。\n"
            " * tools/build_motion_capture.py で作成。手で編集しないでください。\n */\n")
    js = head + "window.SITE_DATA = window.SITE_DATA || {};\nwindow.SITE_DATA.motionCapture = " + \
        json.dumps(out, ensure_ascii=False, separators=(",", ":")) + ";\n"
    open("data/motion-capture.js", "w", encoding="utf-8").write(js)
    print("frames", len(frames), "bytes", len(js), "events", out["events"], "pitch", out["pitch"])


if __name__ == "__main__":
    main(*sys.argv[1:4])
