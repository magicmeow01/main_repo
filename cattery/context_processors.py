from __future__ import annotations

from typing import Dict, Any


def design_settings(request) -> Dict[str, Any]:
    """Expose design/homepage settings to all templates.

    This allows the header and other shared templates to use global width
    and other design values even on non-home pages.
    """
    try:
        from .models import DesignSettings, HomePage, AdvancedSettings
        design = DesignSettings.get_solo()
        homepage = HomePage.get_solo()
        advanced = AdvancedSettings.get_solo()
    except Exception:
        design = None
        homepage = None
        advanced = None
    return {"design": design, "homepage": homepage, "advanced": advanced}
