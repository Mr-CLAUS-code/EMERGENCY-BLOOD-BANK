from django.contrib import admin

# Register your models here.
from .models import Donor

admin.site.register(Donor)


from django.contrib import admin
from .models import (
    BloodBank,
    BloodStock,
    BloodRequest,
    Donation,
    DonationCamp,
    CampRegistration,
    UserProfile
)

admin.site.register([
    BloodBank,
    BloodStock,
    BloodRequest,
    Donation,
    DonationCamp,
    CampRegistration,
    UserProfile
])
