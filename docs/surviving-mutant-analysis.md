# Surviving mutant in the new rerun

Agent B's suite allowed mutant `m001` to survive. The mutation changes the public
function signature from `member=False` to `member=True`.

```python
calculate_total(1000)  # required: 1599; mutant: 1549
```

This is a real behavioral difference. It is not an equivalent mutant.
The test named `test_defaults_and_plain_shipping_boundary` calls the suite's
`assert_total` helper. That helper always supplies `member=member`, so it bypasses
the actual default in the public function. The generated suite's 11 test methods
all pass against both versions, despite its test name suggesting default coverage.

The experiment preserves the original generated tests without repair. This is a
post-run diagnosis of a frozen result, not an additional test added to improve
either agent's score. The root independent evaluator does test defaults, and
the submitted implementation itself still passes all 263 checks.

Own-code mutation populations differ between implementations. This one gap does
not establish that the testing prompt generally makes tests worse. The shared
24-fault comparison remains tied. See the raw mutant and log under results/run-B/.
