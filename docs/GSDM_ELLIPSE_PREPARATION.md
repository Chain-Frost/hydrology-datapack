# GSDM parametric ellipse preparation (candidate)

Use the retained private Figure 6 v1 JSON trace; do not extract the PDF again.
The SHA-256 reviewed for that trace is recorded in Toolkit issue #13.
Run:

    python -m tools.preparation.gsdm_ellipse TRACE.json --sha256 EXPECTED_HASH --output TEMPLATE-V2.json --receipt FIT-RECEIPT.json

This keeps the input and old immutable pack unchanged. Each contour is fit
independently with a centred, scaled, arc-length-weighted linear conic least
squares solution. The closing chord receives no weight. Reject rank deficiency
and non-positive-definite conics. Preserve fitted centre, major/minor axes,
and major-axis angle counterclockwise from local +x. Preserve nominal areas
and I/J nulls unchanged. A/H and all other contour identities retain the
trace order. The v2 runtime uses an equal-axis-factor constraint to enforce
printed nominal areas, not fitted areas, where available.

The separate receipt records fitted aspect ratios, fitted vs nominal areas,
the axis length factor, and approximate radial RMS/max distances before and
after calibration. Radial distances are not exact orthogonal residuals.
The receipt includes exact trace and output digests and the NumPy version.
No fitting parameters or source data belong in public Git.

Compare residuals with the retained vector-path stroke, gap and scale
evidence. Verify nesting after nominal calibration, fit sensitivity,
polygon tessellation convergence and placement/projection/partition closure
using the new Toolkit v2 decoder. This is a candidate, not a scientific
approval or a new BoM parameter formula. If fitted ellipses are not adequate,
retain the discrepancy rather than forcing a shared aspect ratio or centre law.
