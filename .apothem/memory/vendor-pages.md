---
name: vendor-pages
description: How to refresh harness convention pins and handle issues about moved or dead vendor pages
metadata:
  type: reference
---

# Vendor pages

- Run `python scripts/dev/check_vendor_urls.py --harnesses-root src/apothem/harnesses` before you trust an issue's
  list. Vendors move pages in waves. The script reads pins and `templates/` only, so also `git grep` the old address
  in `src/apothem/lib/harness_registry_data.py`, `propagation-manifest.yaml`, `capabilities.yml` files, docstrings
  and tests.
- A pin says what holds now and when it was read, and keeps no log of earlier readings. A refresh also updates two
  more places. Move `--today` in `tests/scripts/test_validate_harness_convention_pins.py`
  to the newest snapshot date. When a quoted version line changes, update `reviewed`, `reviewed_on` and `evidence` in
  `scripts/dev/vendor-release-channels.json`.
- **CodeBuddy.** Its name servers give US networks an address that does not route, so GitHub runners report its pages
  as `unroutable`. Unknown pages answer 200 with an empty shell: compare the body with that of a made-up path, and
  use GET, because HEAD answers 404.
- **Devin.** `docs.devin.ai` serves raw Markdown at `<path>.md`.
- **Trae.** `docs.trae.cn` renders in the browser. The text is in `window._ROUTER_DATA` in the page source.
- **OpenCode.** `opencode.ai/v2/docs/<page>` redirects to `opencode.ai/docs/<page>`. The OpenCode 1 pages are under
  `opencode.ai/v1/docs/`.
