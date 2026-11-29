import uuid
import re
from django.db import models

class CDMixtape(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=100, default="Mi CD-R 001")
    disc_phrase = models.CharField(max_length=100, blank=True, help_text="Frase o fecha en el borde inferior del CD")
    note_text = models.TextField(default="¡Hice este CD para ti! Disfrútalo <3")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} ({self.id})"

class Track(models.Model):
    mixtape = models.ForeignKey(CDMixtape, related_name='tracks', on_delete=models.CASCADE)
    title = models.CharField(max_length=150)
    artist = models.CharField(max_length=150, blank=True)
    audio_url = models.URLField(help_text="Enlace de YouTube")
    lyrics = models.TextField(blank=True, help_text="Letra de la canción")
    order = models.PositiveIntegerField(default=1)

    @property
    def youtube_id(self):
        pattern = r'(?:youtu\.be\/|youtube\.com\/(?:embed\/|v\/|watch\?v=|watch\?.+&v=))([\w-]{11})'
        match = re.search(pattern, self.audio_url)
        return match.group(1) if match else None

    class Meta:
        ordering = ['order']