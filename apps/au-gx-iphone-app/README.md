# AU-GX iPhone Field App

Installable offline-capable Progressive Web App for iPhone Safari. This app is isolated under `apps/au-gx-iphone-app/`; the deployment branch leaves the existing LUMEN CAD `main` branch unchanged.

## Included
- TERRA / SUBTERRA / AQUA environment selection.
- GPS capture and observation records with optional photo attachments.
- External scanner metadata intake and CSV / XYZ / ASCII PLY point-cloud preview (150,000 points / 40 MB).
- Local IndexedDB storage, delete, JSON backup/import and GeoJSON position export.
- Offline app shell after first successful HTTPS load.
- Health endpoint and baseline security headers.

## Boundaries
This is a PWA, not a signed native SwiftUI/App Store binary. Native distribution requires Xcode, Apple signing/provisioning and device testing. Records are local to the browser; there is no cloud sync or server-side data store. Export backups regularly. The app does not control scanner hardware, perform calibrated survey processing, parse LAS/LAZ/E57 or binary PLY, identify minerals, estimate grade, or certify survey accuracy. A standard iPhone 16 does not have the rear LiDAR sensor included on iPhone 16 Pro models.

## Install on iPhone
Open the deployed HTTPS URL in Safari, load it once online, then use Share → Add to Home Screen. Allow location access only when you choose to capture GPS. Keep original scanner files and export JSON backups separately.

## Deployment
Railway uses the branch root `railway.json`, which points to this app's Dockerfile. No existing CAD files or application entry points are changed on `main`.