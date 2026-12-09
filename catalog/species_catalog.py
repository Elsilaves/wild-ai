import json
import sqlite3
import time

from contextlib import closing
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "wild_ai.sqlite3"

API_URL = "https://api.inaturalist.org/v1"
COUNTRY = "Hungary"
TAXA = "Aves,Mammalia"
LANGUAGE = "en"


def fetch_json(endpoint, **params):
    # Construct the iNaturalist API request
    url = f"{API_URL}/{endpoint}?{urlencode(params)}"

    request = Request(
        url,
        headers={"User-Agent": "WildAI/1.0"}
    )

    with urlopen(request, timeout=30) as response:
        return json.load(response)


def prepare_database(db):
    # Initialize the shared species catalog and name cache
    db.executescript("""
        CREATE TABLE IF NOT EXISTS hu_wild_species (
            scientific_name TEXT PRIMARY KEY
        );

        CREATE TABLE IF NOT EXISTS species_common_names (
            scientific_name TEXT NOT NULL,
            locale TEXT NOT NULL,
            common_name TEXT NOT NULL,
            PRIMARY KEY (scientific_name, locale)
        );
    """)


def get_country_id():
    # Retrieve the country identifier
    data = fetch_json(
        "places/autocomplete",
        q=COUNTRY
    )

    for place in data["results"]:
        if (
            place.get("admin_level") == 0
            and place["name"].casefold()
            in {"hungary", "magyarország"}
        ):
            return place["id"]

    raise RuntimeError(f"Country not found: {COUNTRY}")


def fetch_species():
    # Retrieve species observed in Hungary
    place_id = get_country_id()

    species = set()
    page = 1

    while True:
        time.sleep(1)

        data = fetch_json(
            "observations/species_counts",
            place_id=place_id,
            iconic_taxa=TAXA,
            quality_grade="research",
            captive="false",
            rank="species",
            per_page=200,
            page=page,
        )

        for item in data["results"]:
            taxon = item["taxon"]

            if taxon["rank"] == "species":
                species.add(taxon["name"])

        print(f"Page {page} | Species: {len(species)}")

        if page * data["per_page"] >= data["total_results"]:
            break

        if not data["results"]:
            raise RuntimeError("Incomplete species catalog.")

        page += 1

    if not species:
        raise RuntimeError("No species found.")

    return sorted(species)


def load_species():
    # Load species from the shared SQLite database
    with closing(sqlite3.connect(DB_PATH, timeout=30)) as db:

        prepare_database(db)

        rows = db.execute("""
            SELECT scientific_name
            FROM hu_wild_species
            ORDER BY scientific_name
        """).fetchall()

        # Return the existing species catalog
        if rows:
            return [row[0] for row in rows]

        # Download the catalog if the database is empty
        print("Downloading species catalog...")

        species = fetch_species()

        with db:
            db.executemany("""
                INSERT OR IGNORE INTO hu_wild_species (
                    scientific_name
                )
                VALUES (?)
            """, [(name,) for name in species])

        return species


def get_common_name(scientific_name, locale=LANGUAGE):
    # Retrieve the localized common name
    with closing(sqlite3.connect(DB_PATH, timeout=30)) as db:

        prepare_database(db)

        # Check the local cache
        row = db.execute("""
            SELECT common_name
            FROM species_common_names
            WHERE scientific_name = ?
              AND locale = ?
        """, (scientific_name, locale)).fetchone()

        if row and row[0] != scientific_name:
            return row[0]

        # Request the common name from iNaturalist
        try:
            time.sleep(1)

            data = fetch_json(
                "taxa",
                q=scientific_name,
                rank="species",
                locale=locale,
            )

        except (OSError, ValueError) as error:
            print(f"Species name lookup failed: {error}")
            return scientific_name

        # Find the exact scientific name
        for taxon in data.get("results", []):

            if taxon["name"].casefold() != scientific_name.casefold():
                continue

            common_name = taxon.get("preferred_common_name")

            if not common_name:
                break

            # Store the common name in the shared cache
            with db:
                db.execute("""
                    INSERT OR REPLACE INTO species_common_names (
                        scientific_name,
                        locale,
                        common_name
                    )
                    VALUES (?, ?, ?)
                """, (
                    scientific_name,
                    locale,
                    common_name
                ))

            return common_name

        # Fall back to the scientific name
        return scientific_name


if __name__ == "__main__":
    species = load_species()

    print(f"Database: {DB_PATH}")
    print(f"Available species: {len(species)}")