
from django.db import transaction
from django.db.models import F
from django.core.exceptions import ValidationError
from django.utils import timezone
from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver

from .models import Donation, BloodStock, BloodRequest


# Increase blood stock when a new donation is recorded
@receiver(post_save, sender=Donation, dispatch_uid='bankapp.update_blood_stock')
def update_blood_stock(sender, instance, created, **kwargs):

    if created:
        stock, stock_created = BloodStock.objects.get_or_create(
            blood_bank=instance.blood_bank,
            blood_group=instance.donor.blood_group,
            defaults={
                'units_available': instance.units_donated
            }
        )

        if not stock_created:
            BloodStock.objects.filter(pk=stock.pk).update(
                units_available=F('units_available') + instance.units_donated,
                last_updated=timezone.now()
            )


# Remember the previous status of a blood request
@receiver(pre_save, sender=BloodRequest, dispatch_uid='bankapp.remember_request_status')
def remember_request_status(sender, instance, **kwargs):

    if instance.pk:
        previous_status = BloodRequest.objects.filter(
            pk=instance.pk
        ).values_list('status', flat=True).first()

        if previous_status == 'Fulfilled' and instance.status != 'Fulfilled':
            raise ValidationError(
                'A fulfilled blood request cannot be reopened.'
            )

        instance.previous_status = previous_status
    else:
        instance.previous_status = None


# Decrease blood stock when a request becomes fulfilled
@receiver(post_save, sender=BloodRequest,dispatch_uid='bankapp.deduct_blood_stock')
def deduct_blood_stock(sender, instance, created, **kwargs):

    became_fulfilled = (
        instance.status == 'Fulfilled'
        and (
            created
            or instance.previous_status != 'Fulfilled'
        )
    )

    if not became_fulfilled:
        return

    with transaction.atomic():

        stocks = list(
            BloodStock.objects.select_for_update().filter(
                blood_group=instance.blood_group,
                blood_bank__city__icontains=instance.location,
                units_available__gt=0
            ).order_by('pk')
        )

        total_available = sum(
            stock.units_available for stock in stocks
        )

        if total_available < instance.units_required:
            raise ValidationError(
                f'Insufficient blood stock. Available: {total_available} units.'
            )

        remaining = instance.units_required

        for stock in stocks:
            if remaining <= 0:
                break

            quantity = min(stock.units_available, remaining)

            BloodStock.objects.filter(pk=stock.pk).update(
                units_available=F('units_available') - quantity,
                last_updated=timezone.now()
            )

            remaining -= quantity
