
from django import forms
from pathlib import Path
from .models import UploadedFile


class UploadedFileForm(forms.ModelForm):

    class Meta:
        model = UploadedFile

        fields = [
            'title',
            'category',
            'description',
            'file'
        ]

    def clean_file(self):

        uploaded_file = self.cleaned_data.get('file')

        if uploaded_file:

            # Maximum file size: 10 MB
            if uploaded_file.size > 10 * 1024 * 1024:
                raise forms.ValidationError(
                    "File size must not exceed 10 MB."
                )

            # Permitted file extensions
            allowed_extensions = [
                '.pdf',
                '.doc',
                '.docx',
                '.xls',
                '.xlsx',
                '.ppt',
                '.pptx',
                '.jpg',
                '.jpeg',
                '.png',
                '.txt'
            ]

            extension = Path(uploaded_file.name).suffix.lower()

            if extension not in allowed_extensions:
                raise forms.ValidationError(
                    "This file type is not allowed."
                )

        return uploaded_file
