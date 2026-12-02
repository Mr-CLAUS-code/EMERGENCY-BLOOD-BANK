from pathlib import Path

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect
from django.views.decorators.http import require_POST

from .forms import UploadedFileForm
from .models import UploadedFile

def is_file_admin(user):
    return (
        user.is_superuser or
        user.groups.filter(name='Admin').exists()
    )

@login_required
def upload_file(request):

    if request.method == 'POST':

        form = UploadedFileForm(request.POST, request.FILES)

        if form.is_valid():

            uploaded_file = form.save(commit=False)

            uploaded_file.uploaded_by = request.user

            uploaded_file.save()

            messages.success(request, "File uploaded successfully!")

        else:
            messages.error(
                request,
                str(form.errors)
            )

    return redirect('donor')

@login_required
def download_file(request, file_id):

    if is_file_admin(request.user):

        uploaded_file = get_object_or_404(
            UploadedFile,
            id=file_id
        )

    else:

        uploaded_file = get_object_or_404(
            UploadedFile,
            id=file_id,
            uploaded_by=request.user
        )

    try:
        uploaded_file.file.open('rb')

    except (FileNotFoundError, OSError, ValueError):
        raise Http404("File not found")

    return FileResponse(
        uploaded_file.file,
        as_attachment=True,
        filename=Path(uploaded_file.file.name).name
    )