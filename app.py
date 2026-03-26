from flask import Flask, request, send_file, jsonify
import yt_dlp
import uuid

app = Flask(__name__)

@app.route('/info', methods=['POST'])
def info():
    url = request.json['url']

    with yt_dlp.YoutubeDL() as ydl:
        info = ydl.extract_info(url, download=False)

    formats = []
    for f in info['formats']:
        if f.get('format_note') and f.get('ext') == 'mp4':
            formats.append({
                "quality": f['format_note'],
                "format_id": f['format_id']
            })

    return jsonify({
        "title": info['title'],
        "thumbnail": info['thumbnail'],
        "formats": formats
    })


@app.route('/download', methods=['POST'])
def download():
    url = request.json['url']
    type_ = request.json.get('type')
    format_id = request.json.get('format_id')

    unique = str(uuid.uuid4())

    if type_ == "mp3":
        filename = f"{unique}.mp3"
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': f'{unique}.%(ext)s',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
            }],
        }
    else:
        filename = f"{unique}.mp4"
        ydl_opts = {
            'format': format_id if format_id else 'best',
            'outtmpl': f'{unique}.%(ext)s'
        }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

    return send_file(filename, as_attachment=True)

if __name__ == '__main__':
    app.run()
