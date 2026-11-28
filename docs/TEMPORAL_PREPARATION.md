# GTSMR temporal preparation candidate

The Toolkit temporal decoder retains its strict v1 contract. This preparation
policy applies to complete 3-hour source series from the reviewed September 2005
GTSMR workbooks. It is a proposed internal-use preparation, pending [source
qualification](https://github.com/Chain-Frost/pmp-toolkit/issues/12#issuecomment-7243347108).

Use the stored incremental percentages and verify every source cell's precision
before preparation. A workbook display format of `0.00` supplies the
hundredth-percentage-point display resolution. A General-format series is
eligible only when every stored value can be represented exactly in
hundredths. Pass the format evidence with the source values. Retain the
stored precision, even when the displayed value has fewer digits.

Require the complete expected row count, finite nonnegative values and a
positive total. The permitted absolute closure difference is the smaller of
0.05 percentage points and 0.005 percentage points per source interval. Divide
each increment by the same recorded source total using exact rational
arithmetic. Retain the original values, identity, total, divisor and dry
intervals in the private verification record. For AVM, also retain the original
cumulative column and require agreement with the increments within their
combined display precision at each node. Reject a dry/wet disagreement.
The prepared v1 cumulative fractions must preserve wet and dry intervals when
encoded in binary64. Blank areas and durations remain unavailable, and
selection retains the complete standard-area axis.

## 12-hour candidates

The September 2005 Guidebook §4, printed pp. 12–13, gives the 24-hour pattern
and, where applicable GSDM estimates were already calculated for the catchment,
the GSDM short-duration pattern as choices for 12-hour PMP depths. The
candidate preparation maps the entire normalized shape onto the 12-hour
axis. Preserve the original identity, source duration and source locator.
With a 24-hour shape, the native 3-hour nodes correspond to 1.5-hour nodes
on the target axis. GSDM Table 1 remains a duration-normalized source.
The caller needs to establish actual catchment eligibility before explicitly
choosing the GSDM candidate. A nearest standard area alone cannot establish
eligibility. SW WA winter uses available individual storm patterns and has
no AVM. Flood comparison and adoption remain engineering decisions.
[BoM GTSMR guidebook](https://www.bom.gov.au/water/designRainfalls/pmp/gtsmr_cd.shtml)

The [HRS8 report](https://www.bom.gov.au/water/designRainfalls/document/HRS8.pdf)
supports the normalized shape and nearest-area semantics. The closure bound
above is a project preparation candidate. Keep all workbook data and
prepared numerical payloads in authorized private storage.
