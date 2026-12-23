import random
import uuid
from io import BytesIO

from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager
from django.core.files.base import ContentFile
from django.utils.translation import gettext_lazy as _
from PIL import Image, ImageDraw, ImageFont

from apps.core.constants.user_constants import (
    USER_NAME_MAX_LENGTH,
    USER_SURNAME_MAX_LENGTH,
    USER_PHONE_MAX_LENGTH,
    USER_ABOUT_MAX_LENGTH,
    AVATAR_DEFAULT_SIZE,
    AVATAR_COLORS,
)


def load_avatar_font(size):
    """Return the first available system font, or Pillow's default one."""
    for font_name in ('arial.ttf', 'DejaVuSans.ttf'):
        try:
            return ImageFont.truetype(font_name, size)
        except OSError:
            continue
    return ImageFont.load_default(size)


def generate_avatar(name, size=AVATAR_DEFAULT_SIZE):
    """Generate a colored avatar with the first letter of the name"""
    color = random.choice(AVATAR_COLORS)

    image = Image.new('RGB', (size, size), color)
    draw = ImageDraw.Draw(image)

    letter = (name[0].upper() if name else '?')

    font = load_avatar_font(size // 2)

    bbox = draw.textbbox((0, 0), letter, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]

    x = (size - text_width) // 2 - bbox[0]
    y = (size - text_height) // 2 - bbox[1]
    draw.text((x, y), letter, fill='white', font=font)

    buffer = BytesIO()
    image.save(buffer, format='PNG')
    return ContentFile(buffer.getvalue(), name=f'avatar_{uuid.uuid4().hex}.png')


class UserManager(BaseUserManager):
    def create_user(self, email, name, surname, phone, password=None, **extra_fields):
        if not email:
            raise ValueError('Email is required')
        email = self.normalize_email(email)
        user = self.model(email=email, name=name,
                          surname=surname, phone=phone, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, name, surname, phone, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        return self.create_user(email, name, surname, phone, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """Модель пользователя."""

    email = models.EmailField(unique=True, verbose_name=_('Email'))
    name = models.CharField(
        max_length=USER_NAME_MAX_LENGTH, verbose_name=_('Имя'))
    surname = models.CharField(
        max_length=USER_SURNAME_MAX_LENGTH, verbose_name=_('Фамилия'))
    avatar = models.ImageField(
        upload_to='avatars/', blank=True, null=True, verbose_name=_('Аватар'))
    phone = models.CharField(
        max_length=USER_PHONE_MAX_LENGTH, unique=True, verbose_name=_('Телефон'))
    github_url = models.URLField(
        blank=True, null=True, verbose_name=_('GitHub'))
    about = models.TextField(max_length=USER_ABOUT_MAX_LENGTH,
                             blank=True, null=True, verbose_name=_('О себе'))

    is_active = models.BooleanField(default=True, verbose_name=_('Активен'))
    is_staff = models.BooleanField(default=False, verbose_name=_('Персонал'))

    created_at = models.DateTimeField(
        auto_now_add=True, verbose_name=_('Дата создания'))
    updated_at = models.DateTimeField(
        auto_now=True, verbose_name=_('Дата обновления'))

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['name', 'surname', 'phone']

    class Meta:
        ordering = ['-created_at']
        verbose_name = _('Пользователь')
        verbose_name_plural = _('Пользователи')

    def save(self, *args, **kwargs):
        if not self.avatar:
            avatar_file = generate_avatar(self.name)
            self.avatar.save(avatar_file.name, avatar_file, save=False)
        super().save(*args, **kwargs)

    @property
    def full_name(self):
        return f"{self.name} {self.surname}"

    @property
    def owned_projects(self):
        return self.projects.all()

    @property
    def participated_projects(self):
        return self.participating_projects.all()

    def __str__(self):
        return self.full_name
