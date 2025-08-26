from django.contrib import admin
from .models import GateUser, PresenceRecord


@admin.register(GateUser)
class GateUserAdmin(admin.ModelAdmin):
    list_display = ('user', 'team')


@admin.register(PresenceRecord)
class PresenceRecordAdmin(admin.ModelAdmin):
    list_display = ('user', 'manual_username', 'type', 'timestamp', 'recognized')
    list_filter = ('type', 'recognized')
    search_fields = ('manual_username', 'user__user__username')
