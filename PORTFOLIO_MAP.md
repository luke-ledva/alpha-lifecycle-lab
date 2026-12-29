# Portfolio inventory (read-only)

Observed local HEADs; no empirical tape opened. A12 and E3 separate and protected.

| Project | Commit | Evidence boundary |
|---|---|---|
| alpha-crowding-simulator | a17e936 | S; original locked results motivation only |
| order-book-alpha-research | 08abe5e | D A13; independently frozen A12 not accessed |
| adaptive-market-making | 8eb5112 | S and D E3; prospective separate |
| portfolio-risk-engine | eb79212 | historical monthly; no pooling |
| market-making-simulator | a23deca | S analytic baseline |
| volatility-risk-premium | 979550f | historical options; no common clock |
| defense-procurement-alpha | d2c42f7 | retrospective association; spent holdout |
| earnings-alpha-research | 2e15353 | Historical filing research; access/PIT verify before use |

## Freeze fingerprints (read-only documents; no recorded market data)
- prospective_freeze.json: `eaacd6414b94fdd532187f3d7683a9ac2f4af6e8bc3bc8be41245f10ee774e21`
- PROSPECTIVE_DESIGN.md: `74de676c6df76d4deee3e349cc3d18d1b153503f17af55df3483f1b11bbba02f`
- E3_DESIGN.md: `713b8f79e5abaa88634a400627d9e6ac1ea0937d9e9c6a4c72db6861a42891b8`
