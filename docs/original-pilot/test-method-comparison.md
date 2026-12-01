# What the original 13-versus-11 test count means

This note describes the **original pilot**, not the fresh GitHub rerun.

Both original agents created a single Python test module, `tests/test_pricing.py`.
The normal-prompt agent wrote 11 unittest test methods and the testing-focused
agent wrote 13. These are independently organized suites, so there are not two
uniquely identifiable extra modules or two entirely new behavior categories.

## How the methods differ

The normal suite has five pricing-behavior methods, while the testing-focused
suite has seven. Both also have six methods covering zero subtotals, large
integers, and four input-validation categories.

- The normal suite combines default pricing and the ordinary shipping boundary
  in one method. The testing-focused suite separates default/keyword calls from
  regular pricing and shipping.
- The normal suite checks percentage rounding within its member and SAVE10
  methods. The testing-focused suite has a dedicated rounding method.
- The normal suite combines LESS500 ordering and its zero floor. The
  testing-focused suite separates applying the fixed coupon from clamping
  merchandise to zero while retaining shipping.
- The normal suite has a separate cross-discount shipping method. The
  testing-focused suite folds discounted shipping boundaries into its member
  and coupon methods.

Those reorganizations produce the net difference of two methods. A dedicated
method in B does not imply that A omitted the behavior.

## Concrete extra input cases in B

| B's original case | Expected result | Difference from A's original cases |
|---|---:|---|
| `calculate_total(subtotal_cents=1000, coupon="SAVE10", member=True)` | 1499 | Explicit valid call using all keyword arguments in a different order |
| `calculate_total(5264, True, None)` | 5001 | One cent above the discounted free-shipping threshold; A checks the values just below and at it |
| `calculate_total(21, True, None)` | 619 | Additional rounding input; A already checks nearby rounding cases such as 19 and 20 |

B includes additional cases for other discount thresholds and rounding inputs
as well. This table gives examples, rather than an exhaustive set difference.
Both suites still detected all original fixed and automatic mutants, so the
additional methods did not improve the original pilot's measured detection.

## Inspect the exact original tests

- [Normal-prompt original tests](https://github.com/jwatson8/ai-testing-prompt-experiment/blob/pilot-agent-a/tests/test_pricing.py)
- [Testing-focused original tests](https://github.com/jwatson8/ai-testing-prompt-experiment/blob/pilot-agent-b/tests/test_pricing.py)

The fresh rerun has different counts: 10 versus 11 methods. In that rerun, the
testing-focused suite missed a default-argument mutation because its helper always
passed `member` explicitly. See [the separate rerun diagnosis](../surviving-mutant-analysis.md).
