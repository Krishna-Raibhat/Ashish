from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Event, EventRegistration, CustomUser, Post, Comment


class EventRegistrationInline(admin.TabularInline):
    model = EventRegistration
    extra = 0
    readonly_fields = ('user', 'registered_at')
    can_delete = False
    verbose_name = "Attendee"
    verbose_name_plural = "Registered Users"


class EventAdmin(admin.ModelAdmin):
    list_display = ('title', 'venue', 'event_time', 'registration_link', 'created_at')
    search_fields = ('title', 'venue')
    list_filter = ('event_time',)
    inlines = [EventRegistrationInline]  # Shows registered users inline


class EventRegistrationAdmin(admin.ModelAdmin):
    list_display = ('user', 'event', 'registered_at')
    list_filter = ('event',)
    search_fields = ('user__username', 'event__title')


admin.site.register(Event, EventAdmin)
admin.site.register(EventRegistration, EventRegistrationAdmin)


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    model = CustomUser
    list_display = ('username', 'full_name', 'email', 'phone_number', 'is_staff', 'is_active')
    list_filter = ('is_staff', 'is_active')
    search_fields = ('username', 'full_name', 'email')
    ordering = ('username',)
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal info', {'fields': ('full_name', 'email', 'phone_number', 'address')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'full_name', 'email', 'phone_number', 'address', 'password1', 'password2', 'is_staff', 'is_active')}
        ),
    )


class CommentInline(admin.TabularInline):
    model = Comment
    extra = 0
    readonly_fields = ('author', 'content', 'created_at')
    can_delete = False

admin.site.register(Post, type('PostAdmin', (admin.ModelAdmin,), {
    'list_display': ('__str__', 'owner', 'author', 'created_at', 'total_likes'),
    'list_filter': ('created_at',),
    'search_fields': ('content', 'author__username', 'owner__username'),
    'readonly_fields': ('total_likes',),
    'inlines': [CommentInline],
}))

admin.site.register(Comment, type('CommentAdmin', (admin.ModelAdmin,), {
    'list_display': ('__str__', 'post', 'author', 'created_at'),
    'search_fields': ('post__content', 'author__username', 'content'),
    'list_filter': ('created_at',),
}))
