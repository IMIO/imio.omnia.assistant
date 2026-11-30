Changelog
=========


2.0.0 (unreleased)
------------------

- Fill the MCP servers URL (``mcp_url``) from the ``OMNIA_MCP_URL``
  environment variable when the profile is installed. Requires an
  imio.omnia.core with ``apply_env_to_registry``, which also fills it on every
  Zope startup.
  [thomlamb]

- Breaking: migrate to PEP 420 native namespaces (setuptools 81 / Plone 6.2).
  Support Plone 6.1 on Python 3.12 and 3.13, and Plone 6.2 on Python 3.12 to
  3.14. Requires an imio.omnia.core with native namespaces too (its
  ``plone62`` branch, not released yet): release them together.
  [thomlamb]

- Move the package metadata from ``setup.py`` to ``pyproject.toml``, configure
  the package with plone.meta (tox, GitHub Actions, pre-commit) and replace the
  buildout development environment by a uv one on Plone 6.2.3. The
  ``z3c.autoinclude`` entry point becomes a ``plone.autoinclude`` one. Remove
  the buildout files and the Selenium robot test, which can't run on
  plone.app.robotframework 3.
  [thomlamb]

- Import ``INonInstallable``, ``IPloneSiteRoot``, ``IBundleRegistry`` and
  ``get_installer`` from ``plone.base``, and declare the dependencies the code
  imports (``httpx2``, used by the proxy, among them).
  [thomlamb]

- Fix ``update_locale``, which looked for the locales one folder too high:
  replace it by the script of pas.plugins.kimug (``make i18n``).
  [thomlamb]

- Turn the assistant off by default (``enabled``): installing the add-on no
  longer shows the widget to every visitor, each site turns it on in the
  control panel. Sites where it is already installed keep their setting.
  [thomlamb]

- Add MCP server settings to the assistant control panel: the MCP servers URL
  (``mcp_url``) and a checkbox list to pick, among the servers the package
  offers (``omnia`` for now), those whose tools the assistant may use.
  The proxy relays the widget's ``{name}/mcp`` requests to
  ``{mcp_url}/{name}/mcp``. Upgrade step 1004.
  [thomlamb]

- Add a "Visible to" setting (``visible_to``): ``everyone`` by default, or
  ``authenticated`` to hide the assistant from anonymous visitors and refuse
  their proxy requests. Upgrade step 1005.
  [thomlamb]

- Bump @imiobe/omnia-assistant-ui from 2.9.0 to 2.10.0. Its new ``tracing``
  option (Langfuse traces posted to ``{apiServiceUrl}/traces``) stays off:
  the proxy does not relay that path.
  [thomlamb]

- Add a "Trace replies in Langfuse" setting (``tracing``, off by default):
  the widget posts a trace of each reply to ``@@omnia-assistant-api/traces``,
  which the proxy relays as it is to the Omnia gateway's ``/v1/traces``.
  Upgrade step 1006.
  [thomlamb]


1.1 (2026-10-09)
----------------

- Bump @imiobe/omnia-assistant-ui from 0.3.2 to 2.9.0 and replace the HMAC
  token by Plone's CSRF token (``X-CSRF-TOKEN`` header).
  [chris-adam]

- Replace the ``mode`` setting by ``layout`` (``floating`` / ``sidebar``),
  migrated by upgrade step 1003.
  [chris-adam]

- Require imio.omnia.core 1.3: its proxy checks the CSRF token the widget
  sends.
  [duchenean]


1.0 (2026-08-03)
----------------

- OIA-241: Follow imio.omnia.core's httpx -> httpx2 migration in test mocks;
  drop unused httpx dependency.
  [duchenean]

- OIA-241: Bundle the UI from the published npm package
  @imiobe/omnia-assistant-ui (0.3.2) instead of a git submodule.
  [duchenean]


1.0a4 (2026-04-03)
------------------

- Load imio.omnia.core ZCML.
  [aduchene]


1.0a3 (2026-04-03)
------------------

- Re-release because ZCML files were lacking (2).
  [aduchene]


1.0a2 (2026-04-03)
------------------

- Re-release because ZCML files were lacking.
  [aduchene]


1.0a1 (2026-04-03)
------------------

- Initial release.
  [duchenean]
- Added floating/fixed AI chat assistant widget built with Vite + Preact
  and ``@assistant-ui/react``.
  [duchenean]
- Added real-time SSE streaming of chat completions from the
  OpenAI-compatible Omnia gateway.
  [duchenean]
- Added server-side API proxy (``@@omnia-assistant-api``) so upstream
  credentials are never exposed to the browser.
  [duchenean]
- Added HMAC-signed bearer token authentication (2-hour expiration) for
  proxy requests, signed with the Plone site keyring.
  [duchenean]
- Added automatic page content injection as conversation context, with
  configurable CSS selectors, HTML or plain-text mode, and character limit.
  [duchenean]
- Added server-side system prompt (``base_prompt``) injection — no longer
  exposed to the frontend.
  [duchenean]
- Added control panel tab (``@@omnia-assistant-settings``) in the shared
  Omnia settings UI: enable/disable, model selection, display mode
  (floating/fixed), dimensions, disclaimer, and conversation limits.
  [duchenean]
- Added ``IOmniaAssistantAdapter`` extension point for context-specific
  availability, system prompt composition, and frontend config overrides.
  [duchenean]
- Added dynamic model vocabulary fetched from the ``IOmniaOpenAIService``.
  [duchenean]
- Added ``max_messages_per_session`` enforced both client and server-side.
  [duchenean]
- Added keyboard shortcut (Alt+I) to toggle the assistant panel.
  [duchenean]
- Added i18n support (en, fr).
  [duchenean]
