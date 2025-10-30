"""Configuration settings for DJ Press."""

from django.conf import settings as django_settings
from django.core.checks import Error, register

from djpress.app_settings import DJPRESS_SETTINGS

SettingValueType = str | int | bool | list | dict | None


class DJPressSettings:
    """Class to manage DJPress settings."""

    def __getattr__(self, key: str) -> SettingValueType:
        """Retrieve the setting in order of precedence.

        1. From Django settings (if exists)
        2. Default from app_settings.py

        Args:
            key (str): The setting to retrieve

        Returns:
            value (SettingValueType): The value of the setting

        Raises:
            AttributeError: If the setting is not defined
            TypeError: If the setting is defined but has the wrong type
        """
        # First, check if the setting exists in Django settings with DJPRESS_ prefix
        django_setting_key = f"DJPRESS_{key}"
        if hasattr(django_settings, django_setting_key):
            return getattr(django_settings, django_setting_key)
        
        # Fall back to default from app_settings.py
        if key in DJPRESS_SETTINGS:
            return DJPRESS_SETTINGS[key]
        
        # If not found anywhere, raise AttributeError
        raise AttributeError(f"'{self.__class__.__name__}' object has no attribute '{key}'")


# Singleton instance to use across the application
settings = DJPressSettings()


@register()
def check_djpress_settings(**_) -> None:  # noqa: ANN003
    """Validate DJPress settings.

    This runs on start up to ensure that the settings are valid.

    Returns:
        None

    Raises:
        ImproperlyConfigured: If any settings are invalid
    """
    errors = []

    if settings.RSS_ENABLED and not settings.RSS_PATH:
        errors.append(
            Error(
                "RSS_PATH cannot be empty if RSS_ENABLED is True.",
                id="djpress.E001",
            ),
        )

    if settings.CATEGORY_ENABLED and not settings.CATEGORY_PREFIX:
        errors.append(
            Error(
                "CATEGORY_PREFIX cannot be empty if CATEGORY_ENABLED is True.",
                id="djpress.E002",
            ),
        )

    if settings.AUTHOR_ENABLED and not settings.AUTHOR_PREFIX:
        errors.append(
            Error(
                "AUTHOR_PREFIX cannot be empty if AUTHOR_ENABLED is True.",
                id="djpress.E003",
            ),
        )

    return errors
