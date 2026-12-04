from django.contrib import admin

from .models import (
    Application,
    ApplicationChoice,
    ApplicationGuarantor,
    ApplicationStatusHistory,
    Booking,
    BookingStatusHistory,
)


admin.site.register([
    Application,
    ApplicationChoice,
    ApplicationGuarantor,
    ApplicationStatusHistory,
    Booking,
    BookingStatusHistory,
])
