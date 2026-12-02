from django.db import models
from django.conf import settings


class UploadedFile(models.Model):
    CATEGORY_CHOICES = [
    ('document', 'Document'),
    ('image', 'Image'),
    ('spreadsheet', 'Spreadsheet'),
    ('presentation', 'Presentation'),
    ('other', 'Other'),
]
    category = models.CharField(
    max_length=20,
    choices=CATEGORY_CHOICES,
    default='other'
)
    title = models.CharField(max_length=100)

    description = models.TextField(blank=True)

    file = models.FileField(upload_to='user_uploads/')

    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='uploaded_files'
    )

    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
    

