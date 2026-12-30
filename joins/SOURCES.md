# How to reproduce and cite the join check

Ahmadreza Samadi · 30 December 2026 · [English](README.md) · [فارسی](README.fa.md) · [العربية](README.ar.md)

## Two questions, two reporting units

The [2024 rent burden analysis](https://a-samadi.com/studies/rent-burden/) estimates how many renter-occupied housing units have a computable ratio of gross rent to income and how many meet given thresholds. Here we use only the computable denominator. For each of its 386 selected metros, subtract the count with no computed ratio from the total. These are estimates of units, not counts of people. Source fields are estimates 001 and 011 in the U.S. Census Bureau [ACS 2024 1-year B25070 dictionary](https://api.census.gov/data/2024/acs/acs1/groups/B25070.html). [Pinned repository table](https://github.com/ahmadreza-smdi/metro-rent-burden/blob/52d26063861b3e0a5ff0c337bb6d19d7995c8885/metro-rent-burden-2024.csv).

The [rent and ownership scenario study](https://a-samadi.com/studies/rent-own-2026/) uses the [HUD Fair Market Rent data](https://www.huduser.gov/portal/datasets/fmr.html) for FY2027. We use its area identifiers only. Each of three scenarios gives the same set of 649 pairs of metro and area codes. Repeating the three scenarios as observations would add another source of duplicate rows. Keep one set of pairs and verify the counts against the metro table.

The second study contains 393 metro codes. Seven codes with 12 area rows have no match in the first table. These are 10380, 11640, 20580, 25020, 32420, 38660 and 41980. In particular, six Puerto Rico codes do not explain all seven differences. Eagle Pass, TX (20580) is the seventh. The scenario study flags St. Louis (41180) for a partial-county exception. Inclusion here means matching code strings only. We do not allocate counts to HUD areas, combine survey years or infer comparable geographic boundaries.

## Rebuild the exercise inputs without writing files

Save the three published source files below in one directory and run `python3 rebuild.py path/to/directory`. Only line endings are normalized before comparing the source digests. The program rebuilds and checks both projections in memory.

- [metro-rent-burden-2024.csv](https://a-samadi.com/studies/rent-burden/metro-rent-burden-2024.csv)
- [hud-area-scenarios.csv](https://a-samadi.com/studies/rent-own-2026/hud-area-scenarios.csv)
- [metro-scenarios.csv](https://a-samadi.com/studies/rent-own-2026/metro-scenarios.csv)

For an immutable retrieval path, use the same files at the [website source revision](https://github.com/ahmadreza-smdi/ahmadreza-smdi.github.io/tree/b6fb1cf921ed762a5601cd5d5854aea8d95598ac/studies). The [rebuild script](rebuild.py) identifies the expected SHA-256 digests. The source studies retain their data provenance and original limitations.

- [metros.csv](metros.csv) contains one row per selected core based statistical area (CBSA), its name and its computable count.
- [areas.csv](areas.csv) contains one row per distinct CBSA and HUD area code pair in the area study.
- [example.sql](example.sql) uses SQLite to count matches, expose both wrong sums and show a membership test.
- [check.py](check.py) runs fixed comparisons or validates a submitted CSV. A changed input is rejected. Test alternative scenarios in a separate scratch database.

## Attribution

Suggested credit for this exercise follows.

> Samadi, Ahmadreza (2026). Why does a SQL join double count some rows? Offline exercise 1.0. https://github.com/ahmadreza-smdi/metro-rent-burden/tree/main/joins

When citing a result, include the commit you inspected and credit both underlying studies, the Census table and the HUD release. The scenario study's original selection and arrangement are credited to Ahmadreza Samadi under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) where applicable. This exercise retains only its code pairs and changes the layout. Original project code follows [the project license](LICENSE). The federal inputs retain their own source terms. No agency endorsement, independent model evaluation or survey confidence interval is claimed. This companion is separate from the v1.1.1 release of the original analysis.
