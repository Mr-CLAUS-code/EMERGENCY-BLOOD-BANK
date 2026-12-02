
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import Group
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.db.models import Count
from django.contrib import messages

from .forms import (
    DonorForm, SignupForm, BloodRequestForm,
    UserProfileForm, UserUpdateForm
)
from .models import (
    Donor, BloodStock, BloodRequest, Donation,
    DonationCamp, CampRegistration, UserProfile
)

from filemanager.forms import UploadedFileForm
from filemanager.models import UploadedFile
from django.utils import timezone


# Check whether the logged-in user is an Admin
def is_admin(user):
    return (
        user.is_superuser or
        user.groups.filter(name='Admin').exists()
    )


# HOME PAGE
def home(request):
    return render(request, 'index.html')


# DONOR REGISTRATION AND LISTING

# DONOR REGISTRATION, LISTING AND DONATION HISTORY
@login_required
def donor(request):

    if request.method == 'POST':
        form = DonorForm(request.POST)

        if form.is_valid():
            donor_record = form.save(commit=False)
            donor_record.user = request.user
            donor_record.save()

            form = DonorForm()
            success = True
        else:
            success = False

    else:
        form = DonorForm()
        success = False

    if is_admin(request.user):
        donors = Donor.objects.all()
        uploaded_files = UploadedFile.objects.all().order_by('-uploaded_at')

        donations = Donation.objects.select_related(
            'donor', 'blood_bank'
        ).all().order_by('-donation_date')

    else:
        donors = Donor.objects.filter(user=request.user)

        uploaded_files = UploadedFile.objects.filter(
            uploaded_by=request.user
        ).order_by('-uploaded_at')

        donations = Donation.objects.select_related(
            'donor', 'blood_bank'
        ).filter(
            donor__user=request.user
        ).order_by('-donation_date')

    upload_form = UploadedFileForm()

    return render(request, 'donor.html', {
        'form': form,
        'success': success,
        'donors': donors,
        'upload_form': upload_form,
        'uploaded_files': uploaded_files,
        'donations': donations
    })



# BLOOD AVAILABILITY FROM DATABASE

def availability(request):
    blood_group = request.GET.get('blood_group', '')
    location = request.GET.get('location', '')

    blood_stock = BloodStock.objects.select_related(
        'blood_bank'
    ).filter(units_available__gt=0)

    if blood_group:
        blood_stock = blood_stock.filter(
            blood_group=blood_group
        )

    if location:
        blood_stock = blood_stock.filter(
            blood_bank__city__icontains=location
        )

    context = {
        'blood_stock': blood_stock,
        'selected_blood_group': blood_group,
        'selected_location': location,
    }

    return render(request, 'availability.html', context)

# EDIT DONOR INFORMATION
@login_required
def edit_donor(request, donor_id):

    if is_admin(request.user):
        donor = get_object_or_404(
            Donor,
            id=donor_id
        )

    else:
        donor = get_object_or_404(
            Donor,
            id=donor_id,
            user=request.user
        )

    if request.method == 'POST':
        form = DonorForm(request.POST, instance=donor)

        if form.is_valid():
            form.save()
            return redirect('donor')

    else:
        form = DonorForm(instance=donor)

    return render(request, 'edit_donor.html', {
        'form': form,
        'donor': donor
    })


# DELETE DONOR INFORMATION
@login_required
@require_POST
def delete_donor(request, donor_id):

    if is_admin(request.user):
        donor = get_object_or_404(
            Donor,
            id=donor_id
        )

    else:
        donor = get_object_or_404(
            Donor,
            id=donor_id,
            user=request.user
        )

    donor.delete()

    return redirect('donor')


# USER SIGNUP
def signup(request):

    if request.method == 'POST':
        form = SignupForm(request.POST)

        if form.is_valid():
            user = form.save()

            donor_group, created = Group.objects.get_or_create(
                name='Donor'
            )

            user.groups.add(donor_group)

            return redirect('login')

    else:
        form = SignupForm()

    return render(request, 'signup.html', {
        'form': form
    })


# USER LOGIN
def user_login(request):

    if request.method == 'POST':
        form = AuthenticationForm(
            request,
            data=request.POST
        )

        if form.is_valid():
            user = form.get_user()
            login(request, user)

            return redirect('home')

    else:
        form = AuthenticationForm()

    return render(request, 'login.html', {
        'form': form
    })


# USER LOGOUT
def user_logout(request):

    if request.method == 'POST':
        logout(request)
        return redirect('login')

    return redirect('home')


# SESSION AND COOKIE DEMONSTRATION
def session_cookie_demo(request):

    visit_count = request.session.get('visit_count', 0)

    visit_count += 1

    request.session['visit_count'] = visit_count

    if request.user.is_authenticated:
        username = request.user.username
    else:
        username = 'Guest'

    request.session['username'] = username

    preference = request.COOKIES.get(
        'display_preference',
        'light'
    )

    if request.method == 'POST':

        preference = request.POST.get(
            'display_preference',
            'light'
        )

        if preference not in ['light', 'dark']:
            preference = 'light'

    response = render(
        request,
        'session_demo.html',
        {
            'username': username,
            'visit_count': visit_count,
            'preference': preference
        }
    )

    if request.method == 'POST':
        response.set_cookie(
            'display_preference',
            preference,
            max_age=30 * 24 * 60 * 60,
            httponly=True,
            samesite='Lax'
        )

    return response


# CLEAR SESSION INFORMATION
@require_POST
def clear_session_demo(request):

    request.session.pop('visit_count', None)
    request.session.pop('username', None)

    return redirect('home')



@login_required
def blood_request(request):
    success = False

    if request.method == 'POST':
        form = BloodRequestForm(request.POST)

        if form.is_valid():
            new_request = form.save(commit=False)
            new_request.requested_by = request.user
            new_request.save()

            form = BloodRequestForm()
            success = True
    else:
        form = BloodRequestForm()

    my_requests = BloodRequest.objects.filter(
        requested_by=request.user
    ).order_by('-created_at')

    return render(request, 'blood_request.html', {
        'form': form,
        'success': success,
        'my_requests': my_requests
    })


@login_required
def donation_camps(request):
    donor = Donor.objects.filter(user=request.user).first()

    camps = DonationCamp.objects.filter(
        end_date__gte=timezone.localdate()
    ).order_by('start_date')

    message = ''

    if request.method == 'POST':
        camp_id = request.POST.get('camp_id')

        if not donor:
            message = 'Please register as a donor before joining a camp.'

        else:
            camp = get_object_or_404(
                DonationCamp,
                camp_id=camp_id
            )

            if camp.end_date < timezone.localdate():
                message = 'This donation camp has ended.'

            elif CampRegistration.objects.filter(
                donor=donor,
                camp=camp
            ).exists():
                message = 'You are already registered for this camp.'

            else:
                CampRegistration.objects.create(
                    donor=donor,
                    camp=camp
                )
                message = 'Successfully registered for the donation camp!'

    registrations = (
        CampRegistration.objects.filter(donor=donor)
        .select_related('camp')
        if donor else CampRegistration.objects.none()
    )

    return render(request, 'donation_camps.html', {
        'camps': camps,
        'registrations': registrations,
        'message': message,
        'donor': donor
    })


@login_required
def profile_view(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        u_form = UserUpdateForm(request.POST, instance=request.user)
        p_form = UserProfileForm(request.POST, request.FILES, instance=profile)

        if u_form.is_valid() and p_form.is_valid():
            old_image_name = profile.profile_image.name if profile.profile_image else None
            
            u_form.save()
            saved_profile = p_form.save()

            # If a new image was uploaded, remove the old custom image from disk
            if 'profile_image' in request.FILES and old_image_name and 'default_avatar.png' not in old_image_name and old_image_name != saved_profile.profile_image.name:
                try:
                    profile.profile_image.storage.delete(old_image_name)
                except Exception:
                    pass

            messages.success(request, 'Your profile and image have been updated successfully!')
            return redirect('profile')
        else:
            messages.error(request, 'Please check the errors below and try again.')
    else:
        u_form = UserUpdateForm(instance=request.user)
        p_form = UserProfileForm(instance=profile)

    donor_record = Donor.objects.filter(user=request.user).first()
    blood_requests_count = BloodRequest.objects.filter(requested_by=request.user).count()

    return render(request, 'profile.html', {
        'u_form': u_form,
        'p_form': p_form,
        'profile': profile,
        'donor_record': donor_record,
        'blood_requests_count': blood_requests_count,
    })


@login_required
@require_POST
def delete_profile_image(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)

    if profile.profile_image and 'default_avatar.png' not in profile.profile_image.name:
        try:
            profile.profile_image.storage.delete(profile.profile_image.name)
        except Exception:
            pass

    profile.profile_image = 'profile_images/default_avatar.png'
    profile.save()
    messages.success(request, 'Your profile picture has been reset to default.')
    return redirect('profile')

