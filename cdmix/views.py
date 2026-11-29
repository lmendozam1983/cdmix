from django.shortcuts import render, redirect, get_object_or_404
from .models import CDMixtape, Track

def create_cd(request):
    if request.method == "POST":
        title = request.POST.get("title", "Mi CD-R 001").strip() or "Mi CD-R 001"
        disc_phrase = request.POST.get("disc_phrase", "").strip()
        note_text = request.POST.get("note_text", "").strip()

        mixtape = CDMixtape.objects.create(
            title=title,
            disc_phrase=disc_phrase,
            note_text=note_text
        )

        # Limitamos las listas recibidas a un máximo de 5 elementos
        titles = request.POST.getlist("track_title")[:5]
        artists = request.POST.getlist("track_artist")[:5]
        urls = request.POST.getlist("track_url")[:5]
        lyrics_list = request.POST.getlist("track_lyrics")[:5]

        order_count = 1
        for i in range(len(urls)):
            if order_count > 5:
                break
            if urls[i].strip():
                Track.objects.create(
                    mixtape=mixtape,
                    title=(titles[i].strip() if i < len(titles) and titles[i].strip() else f"Pista {order_count}"),
                    artist=artists[i].strip() if i < len(artists) else "",
                    audio_url=urls[i].strip(),
                    lyrics=lyrics_list[i].strip() if i < len(lyrics_list) else "",
                    order=order_count
                )
                order_count += 1

        return redirect("cd_detail", uuid=mixtape.id)

    return render(request, "cdmix/create_cd.html")

def cd_detail(request, uuid):
    mixtape = get_object_or_404(CDMixtape, id=uuid)
    first_track = mixtape.tracks.first()
    return render(request, "cdmix/cd_detail.html", {
        "mixtape": mixtape,
        "first_track": first_track
    })