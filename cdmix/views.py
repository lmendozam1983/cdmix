import urllib.request
import urllib.parse
import urllib.error
from django.shortcuts import render, redirect, get_object_or_404
from .models import CDMixtape, Track

def is_youtube_embeddable(url):
    """Verifica mediante YouTube oEmbed si el video permite reproducción externa."""
    if not url:
        return False
    # Si no es un enlace de YouTube, lo dejamos pasar
    if "youtube.com" not in url and "youtu.be" not in url:
        return True
    try:
        encoded_url = urllib.parse.quote(url, safe="")
        oembed_url = f"https://www.youtube.com/oembed?url={encoded_url}&format=json"
        req = urllib.request.Request(
            oembed_url,
            headers={"User-Agent": "Mozilla/5.0"}
        )
        with urllib.request.urlopen(req, timeout=4) as response:
            return response.status == 200
    except urllib.error.HTTPError as e:
        # 401 o 403 significa que el dueño del video desactivó la inserción (NO EMBED)
        if e.code in (401, 403):
            return False
        return True
    except Exception:
        # Ante fallo de red/timeout no bloqueamos al usuario
        return True

def create_cd(request):
    if request.method == "POST":
        title = request.POST.get("title", "Mi CD-R 001").strip() or "Mi CD-R 001"
        disc_phrase = request.POST.get("disc_phrase", "").strip()
        note_text = request.POST.get("note_text", "").strip()

        titles = request.POST.getlist("track_title")[:5]
        artists = request.POST.getlist("track_artist")[:5]
        urls = request.POST.getlist("track_url")[:5]
        lyrics_list = request.POST.getlist("track_lyrics")[:5]

        # 1. Validar que todos los enlaces permitan reproducción externa antes de guardar
        blocked_tracks = []
        valid_tracks = []

        for i in range(len(urls)):
            url = urls[i].strip()
            if not url:
                continue
            track_title = titles[i].strip() if i < len(titles) and titles[i].strip() else f"Pista {len(valid_tracks) + 1}"
            track_artist = artists[i].strip() if i < len(artists) else ""
            track_lyrics = lyrics_list[i].strip() if i < len(lyrics_list) else ""

            if not is_youtube_embeddable(url):
                blocked_tracks.append(track_title)
            else:
                valid_tracks.append({
                    "title": track_title,
                    "artist": track_artist,
                    "url": url,
                    "lyrics": track_lyrics,
                })

        # Si hay canciones bloqueadas, devolvemos el formulario con aviso y conservando lo escrito
        if blocked_tracks:
            return render(request, "cdmix/create_cd.html", {
                "error_blocked": blocked_tracks,
                "form_title": title,
                "form_disc_phrase": disc_phrase,
                "form_note_text": note_text,
            })

        # 2. Crear el CD y guardar las pistas validadas
        mixtape = CDMixtape.objects.create(
            title=title,
            disc_phrase=disc_phrase,
            note_text=note_text
        )

        for idx, item in enumerate(valid_tracks, start=1):
            Track.objects.create(
                mixtape=mixtape,
                title=item["title"],
                artist=item["artist"],
                audio_url=item["url"],
                lyrics=item["lyrics"],
                order=idx
            )

        return redirect("cd_detail", uuid=mixtape.id)

    return render(request, "cdmix/create_cd.html")

def cd_detail(request, uuid):
    mixtape = get_object_or_404(CDMixtape, id=uuid)
    first_track = mixtape.tracks.first()
    return render(request, "cdmix/cd_detail.html", {
        "mixtape": mixtape,
        "first_track": first_track
    })