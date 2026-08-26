from django.contrib import admin

from .models import MenuItem, NewsletterSignup, Reservation

admin.site.register(Reservation)
admin.site.register(NewsletterSignup)
admin.site.register(MenuItem)
