import sqlite3

from contextlib import closing

from catalog.species_catalog import DB_PATH


def prepare_database(db):
    # Create the shared predictions table
    db.execute("""
        CREATE TABLE IF NOT EXISTS classification_predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id TEXT NOT NULL,
            model TEXT NOT NULL,
            model_id TEXT NOT NULL,
            image_path TEXT NOT NULL,
            scientific_name TEXT NOT NULL,
            common_name TEXT NOT NULL,
            rank INTEGER NOT NULL,
            similarity REAL NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

            UNIQUE (run_id, model, image_path, rank)
        )
    """)


def save_predictions(run_id, model, model_id, results):
    # Store classification results in SQLite
    with closing(sqlite3.connect(DB_PATH, timeout=30)) as db:

        prepare_database(db)

        with db:
            for image_path, predictions in results.items():

                for prediction in predictions:

                    db.execute("""
                        INSERT INTO classification_predictions (
                            run_id,
                            model,
                            model_id,
                            image_path,
                            scientific_name,
                            common_name,
                            rank,
                            similarity
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        run_id,
                        model,
                        model_id,
                        image_path,
                        prediction["scientific_name"],
                        prediction["common_name"],
                        prediction["rank"],
                        prediction["similarity"],
                    ))


def load_predictions(model, run_id=None):
    # Retrieve saved classification results
    with closing(sqlite3.connect(DB_PATH, timeout=30)) as db:

        db.row_factory = sqlite3.Row
        prepare_database(db)

        # Select the latest model run if no run ID is provided
        if run_id is None:
            row = db.execute("""
                SELECT run_id
                FROM classification_predictions
                WHERE model = ?
                ORDER BY id DESC
                LIMIT 1
            """, (model,)).fetchone()

            if row is None:
                return None, {}

            run_id = row["run_id"]

        rows = db.execute("""
            SELECT
                image_path,
                scientific_name,
                common_name,
                rank,
                similarity
            FROM classification_predictions
            WHERE model = ?
              AND run_id = ?
            ORDER BY image_path, rank
        """, (model, run_id)).fetchall()

        results = {}

        # Group predictions by image
        for row in rows:

            image_path = row["image_path"]

            if image_path not in results:
                results[image_path] = []

            results[image_path].append({
                "scientific_name": row["scientific_name"],
                "common_name": row["common_name"],
                "rank": row["rank"],
                "similarity": row["similarity"],
            })

        return run_id, results