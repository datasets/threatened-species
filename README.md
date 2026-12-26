<a className="gh-badge" href="https://datahub.io/core/threatened-species"><img src="https://badgen.net/badge/icon/View%20on%20datahub.io/orange?icon=https://datahub.io/datahub-cube-badge-icon.svg&label&scale=1.25" alt="badge" /></a>

# Threatened Species

Nearly 50,000 species are threatened with extinction, 28% of the 176,000 animals, plants and fungi on the [IUCN Red List](https://www.iucnredlist.org/). The data lists every assessed species with its taxonomy and Red List category, as of July 2026.

This is a snapshot of the Red List dated 28 July 2026. IUCN has published a newer edition since, in December 2026, with 180,000 species, which was not yet in the shared copy when this was built.

## Data

`data/threatened-species.csv` has one row for each species, plus about 2,100 subspecies and varieties, nearly all plants, marked in `infra_rank`. Leave those out to count species. Threatened means critically endangered (`CR`), endangered (`EN`) or vulnerable (`VU`). `LR/nt`, `LR/lc` and `LR/cd` are categories from before 2001, for species not reassessed since. `main_common_name` is the main English name, where there is one.

Versions of this file from before December 2026 left out about 10,000 species, those with the lowest IUCN numbers, among them the tiger, the blue whale and the Asian elephant, because the script skipped the first page of the source. They also had rows for separate populations of a species, which the shared copy doesn't include.

## Source

IUCN, [The IUCN Red List of Threatened Species](https://www.gbif.org/dataset/19491596-35ae-4a91-9a98-85cf505f1bd3), version of 28 July 2026, shared by IUCN through GBIF. To rebuild with the latest shared copy, run `python scripts/data.py`.

## Licence

IUCN shares this copy under [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/). Cite IUCN when you use it.
