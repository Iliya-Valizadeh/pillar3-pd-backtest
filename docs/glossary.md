# Glossary

Each technical term has a heading and one plain sentence. Link a term to its heading
the first time it appears in each file. `make check-docs` checks this.

## Baseline

A simple method, such as always guessing the most common answer, that a model must
beat to be worth using.

## Bootstrap

A way to see how much a number could change: draw many new samples from the test rows,
with repeats allowed, and compute the number again on each one.

## Confidence interval

A range around a measured number that shows how much the number could move if the
test were run again on new data.

## Mean absolute error

The average size of a miss, in the same units as the thing being predicted. Lower is
better.

## Jeffreys interval

An interval for a rate built from a count of successes out of a count of tries. It
uses the Beta distribution with half a success and half a failure added. It behaves
well when the count is small or the rate is close to zero, which is common for
default rates. European supervisors use the matching one-sided test to check whether a
bank's PD is too low.

## Asset correlation

How strongly the borrowers in a portfolio move together. Basel's capital formula gives
every borrower the same one shared shock plus their own luck, and the asset correlation
sets how large the shared shock is. At zero, defaults are independent.

## Low default portfolio

A group of loans where defaults are so rare that the count can be zero for years, such as
loans to banks or governments. A test on so few defaults has little power, so it is more
useful to ask how high the true rate could be and still give that count.

## Pooling years

Testing several years at once. Defaults and obligors of a PD band are added up over the
years, the PD is averaged by the number of obligors, and the result is tested like one big
band.
