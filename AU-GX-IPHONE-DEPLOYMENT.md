# AU-GX iPhone Deployment

The AU-GX app is contained in `apps/au-gx-iphone-app/` on branch `au-gx-iphone-app`. The branch's root `railway.json` selects only the AU-GX Dockerfile. The existing `main` branch remains unchanged.

This release is an installable iPhone Safari PWA, not a signed native iOS binary. Native App Store distribution requires an Xcode build, Apple signing/provisioning and device testing. Data is stored locally in browser IndexedDB; there is no cloud sync or remote database. Export backups regularly. The scan module previews CSV/XYZ and ASCII PLY only and does not certify survey accuracy or identify minerals.

To install: open the Railway HTTPS address in iPhone Safari, load once online, then Share → Add to Home Screen.