"""Build data/threatened-species.csv from the copy of the IUCN Red List that IUCN shares through GBIF.

Source: https://www.gbif.org/dataset/19491596-35ae-4a91-9a98-85cf505f1bd3 (CC BY 4.0), a zip of tab-separated files.
Until December 2026 this script read the IUCN API v3 from page 1; pages there start at 0, so the 10,000 lowest-numbered species were missing.
Usage: python scripts/data.py [path to an already downloaded zip]
"""
import csv
import io
import sys
import tempfile
import urllib.request
import zipfile
from collections import Counter
from pathlib import Path

URL = "https://hosted-datasets.gbif.org/datasets/iucn/iucn-latest.zip"
USER_AGENT = "DataHub (datahub.io)"
OUTPUT = Path(__file__).resolve().parent.parent / "data" / "threatened-species.csv"
FIELDS = [
    "taxonid", "kingdom_name", "phylum_name", "class_name", "order_name", "family_name", "genus_name",
    "scientific_name", "taxonomic_authority", "infra_rank", "infra_name", "category", "main_common_name",
]
# Lower-case names are the categories IUCN used before 2001, still in force for species not reassessed since.
CATEGORIES = {
    "Extinct": "EX", "Extinct in the Wild": "EW", "Critically Endangered": "CR", "Endangered": "EN",
    "Vulnerable": "VU", "Near Threatened": "NT", "Least Concern": "LC", "Data Deficient": "DD",
    "near threatened": "LR/nt", "least concern": "LR/lc", "conservation dependent": "LR/cd",
}
RANKS = {"species": "", "subspecies (plantae)": "subsp.", "subspecies": "ssp.", "variety": "var."}
MIN_ROWS = 170_000
GROUPS = {
    "AMPHIBIA": "Amphibians", "ANTHOZOA": "Corals and anemones", "PINOPSIDA": "Conifers", "CHONDRICHTHYES": "Sharks and rays",
    "MAMMALIA": "Mammals", "REPTILIA": "Reptiles", "ACTINOPTERYGII": "Ray-finned fish", "AVES": "Birds",
}


def rows(archive, name):
    with archive.open(name) as raw:
        text = io.TextIOWrapper(raw, encoding="utf-8", newline="\n")
        for line in text:
            yield [cell.strip() for cell in line.rstrip("\n").split("\t")]


def write_groups():
    """Share of threatened species in eight animal and plant classes, for the chart: data/threatened-by-group.csv."""
    assessed, threatened = Counter(), Counter()
    with OUTPUT.open(newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["class_name"] in GROUPS and not r["infra_rank"]:
                assessed[r["class_name"]] += 1
                threatened[r["class_name"]] += r["category"] in ("CR", "EN", "VU")
    with OUTPUT.with_name("threatened-by-group.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["species_group", "species_assessed", "species_threatened", "percent_threatened"])
        for c in sorted(assessed, key=lambda c: -threatened[c] / assessed[c]):
            writer.writerow([GROUPS[c], assessed[c], threatened[c], round(100 * threatened[c] / assessed[c], 1)])


def build(path):
    with zipfile.ZipFile(path) as archive:
        category = {r[0]: CATEGORIES[r[5]] for r in rows(archive, "distribution.txt") if r[2] == "Global"}
        common = {r[0]: r[2] for r in rows(archive, "vernacularname.txt") if r[1] == "eng" and r[3] == "true"}
        out = []
        for r in rows(archive, "taxon.txt"):
            if r[12] != "accepted":
                continue
            rank = RANKS[r[10]]
            name = " ".join(part for part in (r[7], r[8], rank, r[11]) if part)
            out.append([r[0], *r[2:8], name, r[9], rank, r[11], category[r[0]], common.get(r[0], "")])
    out.sort(key=lambda r: int(r[0]))
    if len(out) < MIN_ROWS or len({r[0] for r in out}) != len(out):
        raise SystemExit(f"Unexpected number of rows or repeated ids ({len(out)}); refusing to overwrite the data")
    with OUTPUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(FIELDS)
        writer.writerows(out)
    write_groups()
    print(f"Wrote {len(out)} rows")


def main():
    if len(sys.argv) > 1:
        return build(sys.argv[1])
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "iucn.zip"
        request = urllib.request.Request(URL, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(request, timeout=120) as response, path.open("wb") as f:
            while chunk := response.read(1 << 20):
                f.write(chunk)
        build(path)


if __name__ == "__main__":
    main()
