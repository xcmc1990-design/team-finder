from urllib.parse import urlparse

from django.core.exceptions import ValidationError


def validate_github_url(value):
    """Validate that the URL is a valid GitHub URL."""
    if not value:
        return value

    parsed = urlparse(value)
    if parsed.netloc not in ['github.com', 'www.github.com']:
        raise ValidationError('Ссылка должна вести на GitHub (github.com)')

    return value
