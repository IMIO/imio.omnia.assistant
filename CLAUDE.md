# imio.omnia.assistant

Plone 6 add-on providing the Omnia AI chat assistant for Plone. It adds a configurable assistant widget to pages, uses the shared Omnia settings and proxy infrastructure from `imio.omnia.core`, and streams chat completions through the OpenAI-compatible Omnia gateway.

## Project layout

```
src/imio/omnia/assistant/
├── browser/
│   ├── controlpanel.py         # @@omnia-assistant-settings registry form + model and MCP server vocabularies
│   ├── viewlets.py             # Injects runtime config into pages
│   ├── templates/
│   │   └── omnia_assistant_config.pt
│   │                           # <script> setting window.omnia_assistant_settings
│   ├── resources/              # package.json pinning the published npm UI bundle
│   ├── static/                 # Built JS bundle served by Plone
│   │   └── omnia-assistant-ui.js
│   └── configure.zcml          # Static resources, viewlet, vocabulary, control panel
├── profiles/
│   ├── default/
│   │   ├── actions.xml         # Control panel tab registration
│   │   ├── browserlayer.xml    # Browser layer registration
│   │   ├── metadata.xml        # Profile metadata & dependency on imio.omnia.core
│   │   ├── registry/
│   │   │   └── main.xml        # Assistant settings + Plone bundle registry
│   │   └── rolemap.xml         # Role-permission mappings
│   └── uninstall/              # GenericSetup uninstall profile
├── locales/                    # i18n (en, fr)
├── tests/                      # Setup, control panel, proxy, viewlet tests
├── interfaces.py               # IImioOmniaAssistantLayer
├── setuphandlers.py            # HiddenProfiles, post_install, uninstall hooks
├── testing.py                  # IMIO_OMNIA_ASSISTANT_*_TESTING fixtures
├── configure.zcml              # Root ZCML — profiles, browser include
└── permissions.zcml            # Permission definitions
```

## Frontend (JS)

The chat widget is developed in its own repository and published to npm as
[`@imiobe/omnia-assistant-ui`](https://gitlab.imio.be/ia/omnia-assistant-ui).
`browser/resources/package.json` pins the version consumed here; `make
build-js` copies its built `dist/` file into the committed asset under
`browser/static/`.

The published package ships a single self-contained UMD bundle (React and
CSS both bundled inside, rendered in a shadow root) — there is no separate
CSS file to copy.

### Bumping the UI version

1. Edit `browser/resources/package.json` — bump the
   `@imiobe/omnia-assistant-ui` version.
2. `cd src/imio/omnia/assistant/browser/resources && npm install` (refreshes
   `package-lock.json`).
3. `make build-js` from the package root (copies the new
   `omnia-assistant-ui.umd.cjs` to `browser/static/omnia-assistant-ui.js`).
4. Commit `package.json`, `package-lock.json`, and the updated
   `browser/static/omnia-assistant-ui.js` together.

```bash
make build-js                   # npm ci + copy dist to static/
make clean-js                   # Remove built artifact from static/
```

### How the widget is loaded

1. `omnia-assistant-ui.js` (self-contained, React and styles bundled inside) is registered as the `plone.bundles/omnia-assistant` bundle.
2. The `OmniaAssistantConfigViewlet` injects `window.omnia_assistant_settings` into the page header.
3. The frontend bundle auto-mounts the assistant using that config.

### Config bridge (viewlet)

The `OmniaAssistantConfigViewlet` reads registry values and points the frontend at the local proxy:

- `api_service_url` → `context.absolute_url()/@@omnia-assistant-api`
- `request_headers` → `{"X-CSRF-TOKEN": plone.protect.authenticator.createToken()}`, merged with any `request_headers` from `_get_config_overrides()`; the widget (>= 2.9) adds them to its chat and MCP requests
- `model`, `include_page_content`, `page_content_selector`, `page_content_clean`, `max_context_chars`, `layout`, `initial_width`, `initial_height`, `disclaimer` → from `IOmniaAssistantSettings`
- `tracing` → from the registry; the widget then posts OTLP spans to `@@omnia-assistant-api/traces`, which the proxy relays unchanged (no prompt injection, no message limit) to `{openai_api_url}/traces`, i.e. the gateway's `/v1/traces`; 404 when the setting is off
- `mcp_servers` → the selected server names (URLs stay server-side); the widget calls `@@omnia-assistant-api/{name}/mcp`, which the proxy relays to `{mcp_url}/{name}/mcp` (no system prompt injection; Omnia credentials only for `imio.be` hosts)

The widget (2.x) sends no `Authorization` header. The proxy relies on the view permission (the same-origin fetch carries the session cookie), the Origin check and the CSRF token (403 when missing or invalid). Upstream credentials stay server-side.

The page is not sent up front: the widget offers the model a `read_page` tool that runs in the browser. The configured model must support tool calling, and `base_prompt` should tell it to call `read_page`.

The `base_prompt` registry setting is no longer exposed to the browser for the
Plone integration. It is injected server-side by the assistant proxy.

## Development

`make help` lists the targets: `make install` builds a uv environment on Plone
6.2.3, `make start` serves it on port 8080 (admin:admin), `make test`,
`make lint` and `make format` run tox.

- Native namespaces (PEP 420): `src/imio/` and `src/imio/omnia/` hold only
  folders, no `__init__.py`. Metadata lives in `pyproject.toml`; `setup.py` is
  only `setup()`.
- `imio.omnia.core` and `imio.helpers` are not released with native namespaces
  yet: `mx.ini` checks out their `plone62` branches in `sources/`, and tox
  installs them from GitHub (`test_deps_additional` in `.meta.toml`). Drop both
  once they are released.
- Tests: `zope-testrunner` over `tests/test_*.py`. The test extra requires
  `imio.omnia.core[test]`, whose testing module the layer extends.
- plone.meta 2.12.0 generates `tox.ini`, `.flake8`, `.pre-commit-config.yaml`,
  `.github/` and the part of `pyproject.toml` outside the manual markers.
  Change them through `.meta.toml`, then run
  `uvx --from plone.meta config-package --branch current .`.
- The pre-commit hook (installed by `make install`) formats and lints each
  commit: run `make format` first. `tox -e dependencies` checks that
  `pyproject.toml` declares every package the code imports.
- i18n domain: `imio.omnia.assistant` — use `from imio.omnia.assistant import _` for message strings.

## Registry settings

Stored under `imio.omnia.assistant.browser.controlpanel.IOmniaAssistantSettings`:

- `enabled` — Enable or disable the assistant globally (off by default)
- `model` — Model name selected from the OpenAI-compatible API
- `base_prompt` — System prompt injected server-side for every conversation
- `include_page_content` — Include current page content as context
- `page_content_selector` — CSS selector used to extract page content
- `page_content_clean` — Use plain text (`innerText`) instead of HTML
- `max_context_chars` — Max characters of page content injected as context
- `max_messages_per_session` — Max number of user messages allowed per conversation
- `layout` — Panel layout: `floating` or `sidebar`
- `initial_width` — Initial panel width in pixels
- `initial_height` — Initial panel height in pixels
- `disclaimer` — Optional disclaimer shown at the bottom of the panel
- `visible_to` — `everyone` (default) or `authenticated`: anonymous visitors neither get the widget nor can call the proxy
- `tracing` — Trace each reply in Langfuse through the Omnia gateway (default off)
- `mcp_url` — Base URL of the MCP servers; each server answers at `{mcp_url}/{name}/mcp`. Filled from `OMNIA_MCP_URL` by imio.omnia.core's `apply_env_to_registry`: on Zope startup, and by this package's `post_install` (core's own install runs before these records exist)
- `mcp_servers` — Selected MCP servers (checkboxes, vocabulary `imio.omnia.assistant.mcp_servers` built from the `MCP_SERVERS` constant in `browser/controlpanel.py`: Omnia has no endpoint listing them yet)

The install profile registers the assistant JS bundle in Plone's bundle registry.

## Architecture notes

- Depends on `imio.omnia.core` for the shared control panel wrapper and the base OpenAI proxy implementation that the assistant subclasses at `@@omnia-assistant-api`.
- Auto-included in Plone via the `plone.autoinclude.plugin` entry point (target: `plone`).
- Browser layer `IImioOmniaAssistantLayer` gates all views and overrides — only active when the add-on is installed.
- Control panel view is registered at `@@omnia-assistant-settings` and requires `cmf.ManagePortal`.
- `IOmniaAssistantAdapter` is the assistant extension point for context/request-specific availability, server-side system prompt composition, and frontend config overrides. The default `OmniaAssistantAdapter` reads `enabled` and `base_prompt` from the registry.
- Available models are fetched dynamically through the `IOmniaOpenAIService` adapter exposed by `imio.omnia.core`.
- The frontend talks only to the local proxy, not directly to the upstream OpenAI-compatible endpoint.
