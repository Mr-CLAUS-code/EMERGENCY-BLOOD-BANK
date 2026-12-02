from django.conf import settings
from django.db import models
from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch import receiver

# Create your models here.

class Donor(models.Model):
    user = models.ForeignKey(
    settings.AUTH_USER_MODEL,
    on_delete=models.SET_NULL,
    null=True,
    blank=True,
    related_name='donor_records'
    )

    name = models.CharField(max_length=100)
    age = models.PositiveIntegerField()
    gender = models.CharField(max_length=10)
    blood_group = models.CharField(max_length=5)
    phone = models.CharField(max_length=15)
    location = models.CharField(max_length=100)
    last_donation = models.DateField(null=True, blank=True)
    availability = models.CharField(max_length=20, default='Available')
    
    def __str__(self):
        return self.name


class BloodBank(models.Model):

    bank_id = models.AutoField(primary_key=True)

    bank_code = models.CharField(
        max_length=20,
        unique=True
    )

    bank_name = models.CharField(max_length=150)

    address = models.TextField()

    city = models.CharField(max_length=100)

    contact_number = models.CharField(max_length=15)

    def __str__(self):
        return self.bank_name


class BloodStock(models.Model):

    stock_id = models.AutoField(primary_key=True)

    blood_bank = models.ForeignKey(
        BloodBank,
        on_delete=models.CASCADE,
        related_name='blood_stocks'
    )

    blood_group = models.CharField(max_length=5)

    units_available = models.IntegerField(default=0)

    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['blood_bank', 'blood_group'],
                name='unique_bank_blood_group'
            ),
            models.CheckConstraint(
                condition=models.Q(units_available__gte=0),
                name='blood_units_nonnegative'
            )
        ]

    def __str__(self):
        return f"{self.blood_bank.bank_name} - {self.blood_group}"

class BloodRequest(models.Model):

    request_id = models.AutoField(primary_key=True)

    requested_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='blood_requests'
    )

    blood_group = models.CharField(max_length=5)

    units_required = models.PositiveIntegerField()

    location = models.CharField(max_length=100)

    urgency = models.CharField(
        max_length=20,
        choices=[
            ('Low', 'Low'),
            ('Medium', 'Medium'),
            ('High', 'High')
        ]
    )

    status = models.CharField(
        max_length=20,
        default='Pending'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(units_required__gt=0),
                name='blood_request_units_positive'
            )
        ]

    def __str__(self):
        return f"{self.blood_group} - {self.location} - {self.status}"

class Donation(models.Model):

    donation_id = models.AutoField(primary_key=True)

    donor = models.ForeignKey(
        Donor,
        on_delete=models.PROTECT,
        related_name='donations'
    )

    blood_bank = models.ForeignKey(
        BloodBank,
        on_delete=models.PROTECT,
        related_name='donations'
    )

    donation_camp = models.ForeignKey(
        'DonationCamp',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='donations'
    )

    donation_date = models.DateField()

    units_donated = models.PositiveIntegerField()

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(units_donated__gt=0),
                name='donation_units_positive'
            )
        ]

    def __str__(self):
        return f"{self.donor.name} - {self.donation_date}"

class DonationCamp(models.Model):

    camp_id = models.AutoField(primary_key=True)

    camp_name = models.CharField(max_length=150)

    venue = models.CharField(max_length=200)

    city = models.CharField(max_length=100)

    start_date = models.DateField()

    end_date = models.DateField()

    def __str__(self):
        return self.camp_name

class CampRegistration(models.Model):

    registration_id = models.AutoField(primary_key=True)

    donor = models.ForeignKey(
        Donor,
        on_delete=models.CASCADE,
        related_name='camp_registrations'
    )

    camp = models.ForeignKey(
        DonationCamp,
        on_delete=models.CASCADE,
        related_name='registrations'
    )

    registered_at = models.DateTimeField(auto_now_add=True)

    attendance_status = models.CharField(
        max_length=20,
        choices=[
            ('Registered', 'Registered'),
            ('Attended', 'Attended'),
            ('Absent', 'Absent')
        ],
        default='Registered'
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['donor', 'camp'],
                name='unique_donor_camp_registration'
            )
        ]

    @transaction.atomic
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.donor.name} - {self.camp.camp_name}"


class UserProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='profile'
    )
    profile_image = models.ImageField(
        upload_to='profile_images/',
        default='profile_images/default_avatar.png',
        blank=True,
        null=True
    )
    phone = models.CharField(max_length=15, blank=True)
    bio = models.TextField(max_length=300, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username}'s Profile"

    @property
    def image_url(self):
        if self.profile_image and hasattr(self.profile_image, 'url'):
            return self.profile_image.url
        return settings.MEDIA_URL + 'profile_images/default_avatar.png'


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_or_save_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)
    else:
        UserProfile.objects.get_or_create(user=instance)

