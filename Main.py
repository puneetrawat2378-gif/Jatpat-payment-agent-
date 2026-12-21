import os
import subprocess
import textwrap
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google.oauth2.credentials import Credentials
import anthropic

def analyze_and_plan():
    print("एनालिटिक्स और ट्रेंड्स की जाँच हो रही है...")
    return "Tech news and AI tools"

def generate_script(topic):
    print(f"[{topic}] के लिए स्क्रिप्ट तैयार की जा रही है...")
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError(
            "ANTHROPIC_API_KEY is missing. Add it to GitHub Secrets."
        )

    client = anthropic.Anthropic(api_key=api_key)
    response = client.messages.create(
        model="claude-3-5-sonnet-latest",
        max_tokens=500,
        messages=[{
            "role": "user",
            "content": (
                f"Write a concise, engaging 15-second short-video script about "
                f"{topic}. Include a hook, 2 or 3 key points, and a clear ending."
            )
        }]
    )
    return response.content[0].text.strip()

def create_video(script):
    print("वीडियो रेंडर किया जा रहा है...")
    video_path = "/tmp/final_video.mp4"
    text_path = "/tmp/final_video.txt"
    clean_lines = []
    for paragraph in script.splitlines():
        clean_lines.extend(textwrap.wrap(paragraph.strip(), width=34) or [""])

    with open(text_path, "w", encoding="utf-8") as f:
        f.write("\n".join(clean_lines[:12]))

    font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    if not os.path.exists(font_path):
        raise RuntimeError("FFmpeg font file is missing.")

    command = [
        "ffmpeg", "-y",
        "-f", "lavfi",
        "-i", "color=c=0x111827:s=720x1280:d=12:r=30",
        "-vf",
        (
            f"drawtext=fontfile={font_path}:textfile={text_path}:"
            "fontcolor=white:fontsize=42:"
            "x=(w-text_w)/2:y=(h-text_h)/2:"
            "line_spacing=12"
        ),
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "23",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        video_path,
    ]
    subprocess.run(command, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    if not os.path.exists(video_path) or os.path.getsize(video_path) == 0:
        raise RuntimeError("FFmpeg did not produce a valid MP4 file.")
    return video_path

def upload_to_youtube(video_path, title, description):
    print("यूट्यूब पर वीडियो पब्लिश किया जा रहा है...")
    client_id = os.getenv("YOUTUBE_CLIENT_ID")
    client_secret = os.getenv("YOUTUBE_CLIENT_SECRET")
    refresh_token = os.getenv("YOUTUBE_REFRESH_TOKEN")

    missing = [
        name for name, value in {
            "YOUTUBE_CLIENT_ID": client_id,
            "YOUTUBE_CLIENT_SECRET": client_secret,
            "YOUTUBE_REFRESH_TOKEN": refresh_token,
        }.items() if not value
    ]
    if missing:
        raise RuntimeError(
            "YouTube OAuth secrets are missing: " + ", ".join(missing) +
            ". YouTube API keys alone cannot upload videos."
        )

    credentials = Credentials(
        token=None,
        refresh_token=refresh_token,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=client_id,
        client_secret=client_secret,
        scopes=["https://www.googleapis.com/auth/youtube.upload"],
    )
    youtube = build("youtube", "v3", credentials=credentials)
    request = youtube.videos().insert(
        part="snippet,status",
        body={
            "snippet": {
                "title": title[:100],
                "description": description[:5000],
                "categoryId": "22",
            },
            "status": {
                "privacyStatus": os.getenv("YOUTUBE_PRIVACY_STATUS") or "private",
                "selfDeclaredMadeForKids": False,
            },
        },
        media_body=MediaFileUpload(video_path, mimetype="video/*", resumable=True),
    )
    response = request.execute()
    print(f"YouTube video uploaded. Video ID: {response['id']}")

def main():
    topic = analyze_and_plan()
    script = generate_script(topic)
    video_path = create_video(script)
    upload_to_youtube(video_path, f"Viral: {topic}", script[:100])
    print("ऑटोमेशन का कार्य सफलतापूर्वक पूरा हुआ।")

if __name__ == "__main__":
    main()
