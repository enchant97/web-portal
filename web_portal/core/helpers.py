"""
Misc functions that will assist with other modules
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable

from functools import wraps
from typing import Any
from urllib.parse import urlparse

from quart import Response, current_app, redirect, request, url_for

from web_portal.database import models


async def get_system_setting(
    key: str, /, *, default: Any = None, skip_cache: bool = False
) -> Any | None:
    """
    Gets a system setting stored in db or from cache

        :param key: The setting's key
        :param default: The default value to use if no setting was found, defaults to None
        :param skip_cache: Whether the skip cache and load from db directly, defaults to False
        :return: The loaded value or None
    """
    value = None

    if not skip_cache:
        value = current_app.config.get(key)

    if value is None:
        setting_row = await models.SystemSetting.get_or_none(key=key)
        if setting_row is not None:
            value = setting_row.value
            # update cache for next time
            current_app.config[key] = value

    return value if value is not None else default


async def set_system_setting(key: str, value: Any, /):
    """
    Set a system setting stored in db and updates cache

        :param key: The setting's key
        :param value: Value to update setting to
    """
    await models.SystemSetting.update_or_create(key=key, defaults={"value": value})
    current_app.config[key] = value


async def remove_system_setting(key: str, /):
    """
    Removes a set system setting stored in db and cache

        :param key: The setting's key
    """
    await models.SystemSetting.filter(key=key).delete()
    current_app.config.pop(key, None)


def is_safe_back_to(target: str | None) -> bool:
    """
    Whether a back_to target is safe to redirect to.

    Only same-site, absolute paths are allowed (e.g. "/dashboard"). Absolute URLs,
    scheme-relative URLs ("//evil.test", "/\\evil.test") and anything carrying a
    scheme or host are rejected, to prevent an open redirect to an attacker site.

        :param target: The candidate back_to value
        :return: True if the value is a safe same-site path
    """
    if not target:
        return False
    # Some browsers treat a backslash as a forward slash, so reject them outright.
    if "\\" in target:
        return False
    parsed = urlparse(target)
    if parsed.scheme or parsed.netloc:
        return False
    # Must be an absolute path on this site, and not scheme-relative ("//host").
    return target.startswith("/") and not target.startswith("//")


def redirect_using_back_to(func: Callable) -> Callable:
    """
    Used to decorate a Quart response,
    allowing redirects to a provided back_to request arg
    """

    @wraps(func)
    async def wrapper(*args: Any, **kwargs: Any) -> Response:
        response = await func(*args, **kwargs)
        if response is not None:
            # allow the function to overide wrapper
            return response
        # redirect from request args, but only to a safe same-site path
        back_to_url = request.args.get("back_to")
        if is_safe_back_to(back_to_url):
            return redirect(back_to_url)
        # failover if nothing else applies
        return redirect(url_for("portal.portal"))

    return wrapper
