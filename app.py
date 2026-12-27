import os
import re
import shutil
import tempfile

from flask import Flask, jsonify, render_template, request, send_file
from yt_dlp import YoutubeDL

app = Flask(__name__, static_folder="public", static_url_path="")

YT_REGEX = re.compile(
    r"^(https?://)?(www\.)?(youtube\.com/(watch\?v=|shorts/)|youtu\.be/)[\w-]{11}"
)


def is_valid(url):
    return bool(YT_REGEX.match(url or ""))


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/info", methods=["POST"])
def info():
    url = (request.get_json(silent=True) or {}).get("url", "").strip()
    if not is_valid(url):
        return jsonify(error="Invalid YouTube link"), 400
    try:
        with YoutubeDL({"quiet": True, "noplaylist": True}) as ydl:
            data = ydl.extract_info(url, download=False)
    except Exception:
        return jsonify(error="Could not fetch video info"), 500

    return jsonify(
        title=data.get("title"),
        thumbnail=data.get("thumbnail"),
        duration=data.get("duration"),
        uploader=data.get("uploader"),
        video_id=data.get("id"),
    )


@app.route("/api/download")
def download():
    url = request.args.get("url", "").strip()
    kind = request.args.get("type", "mp4")
    if not is_valid(url):
        return jsonify(error="Invalid YouTube link"), 400

    tmp = tempfile.mkdtemp()
    opts = {
        "quiet": True,
        "noplaylist": True,
        "outtmpl": os.path.join(tmp, "%(title).80s.%(ext)s"),
    }
    if kind == "mp3":
        opts.update(
            format="bestaudio/best",
            postprocessors=[
                {
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "mp3",
                    "preferredquality": "192",
                }
            ],
        )
    else:
        opts.update(
            format="bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
            merge_output_format="mp4",
        )

    try:
        with YoutubeDL(opts) as ydl:
            ydl.extract_info(url, download=True)
        filename = os.listdir(tmp)[0]
        path = os.path.join(tmp, filename)
    except Exception:
        shutil.rmtree(tmp, ignore_errors=True)
        return jsonify(error="Download failed"), 500

    response = send_file(path, as_attachment=True, download_name=filename)
    response.call_on_close(lambda: shutil.rmtree(tmp, ignore_errors=True))
    return response


if __name__ == "__main__":
    app.run(debug=True)
app.run(host="0.0.0.0", port=5000, debug=False)