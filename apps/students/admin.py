from django.contrib import admin

from .models import Document, Guarantor, StudentProfile, University


admin.site.register([StudentProfile, University, Guarantor, Document])
