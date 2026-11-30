from imio.omnia.core.settings import apply_env_to_registry
from plone import api
from plone.base.interfaces import INonInstallable
from zope.interface import implementer


@implementer(INonInstallable)
class HiddenProfiles:

    def getNonInstallableProfiles(self):
        """Hide uninstall profile from site-creation and quickinstaller."""
        return [
            "imio.omnia.assistant:uninstall",
        ]

    def getNonInstallableProducts(self):
        """Hide the upgrades package from site-creation and quickinstaller."""
        return ["imio.omnia.assistant.upgrades"]


def post_install(context):
    """Fill the settings from the environment variables (OMNIA_MCP_URL).

    imio.omnia.core's install filled its own ones, before this package's
    records existed.
    """
    apply_env_to_registry(api.portal.get_tool("portal_registry"))


def uninstall(context):
    """Uninstall script"""
    from plone.registry.interfaces import IRegistry
    from zope.component import getUtility

    registry = getUtility(IRegistry)

    # Disable assistant bundles
    for bundle_name in ("omnia-assistant-preact", "omnia-assistant"):
        key = f"plone.bundles/{bundle_name}.enabled"
        if key in registry.records:
            registry[key] = False
