# LUMEN CAD — planar rectification and multi-reference calibration

## Planar perspective correction
The perspective module accepts four manually selected corners in top-left, top-right, bottom-right, bottom-left order and applies a four-point homography. It validates finite coordinates, convex perimeter order, and minimum area. Output dimensions may be supplied explicitly or estimated from the longest opposing edges.

## Multi-reference calibration
The calibration module accepts 2–100 independent reference spans on the same rectified plane. It calculates an aggregate scale as total known millimetres divided by total measured pixels and checks each span's scale against a configurable relative-deviation threshold. Disagreement is flagged for review rather than silently averaged into a trusted result.

## Engineering boundaries
- Neither operation infers a physical dimension from an image without user-provided measurements.
- Perspective correction is valid for one planar surface and does not correct lens distortion.
- References must share the same plane after rectification.
- A consistency pass does not independently verify reference lengths or create traceable uncertainty.
- Calibrate after rectification; perspective warping changes pixel geometry.
- Existing pipeline is not changed to automatically invoke either module in this increment. Integration requires an explicit operator-selected corner set and reference spans.
