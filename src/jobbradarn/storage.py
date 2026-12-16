import sqlite3
from pathlib import Path

import numpy as np

DB_PATH = Path("data") / "jobbradarn.db"


def connect(path: Path = DB_PATH) -> sqlite3.Connection:
    path.parent.mkdir(exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    create_tables(conn)
    return conn


def create_tables(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS ads (
            id TEXT PRIMARY KEY,
            headline TEXT,
            employer TEXT,
            municipality TEXT,
            published TEXT,
            url TEXT,
            description TEXT
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS chunks (
            ad_id TEXT,
            chunk_index INTEGER,
            text TEXT,
            vector BLOB,
            PRIMARY KEY (ad_id, chunk_index)
        )
        """
    )


def save_ads(conn: sqlite3.Connection, ads: list[dict]) -> None:
    conn.executemany(
        """
        INSERT OR REPLACE INTO ads
            (id, headline, employer, municipality, published, url, description)
        VALUES
            (:id, :headline, :employer, :municipality, :published, :url, :description)
        """,
        ads,
    )
    conn.commit()


def count_ads(conn: sqlite3.Connection) -> int:
    return conn.execute("SELECT COUNT(*) FROM ads").fetchone()[0]


def load_ads(conn: sqlite3.Connection) -> list[dict]:
    rows = conn.execute("SELECT * FROM ads").fetchall()
    return [dict(row) for row in rows]


def ads_without_chunks(conn: sqlite3.Connection) -> list[dict]:
    rows = conn.execute(
        "SELECT * FROM ads WHERE id NOT IN (SELECT ad_id FROM chunks)"
    ).fetchall()
    return [dict(row) for row in rows]


def save_chunks(
    conn: sqlite3.Connection, chunks: list[dict], vectors: np.ndarray
) -> None:
    rows = []
    for chunk, vector in zip(chunks, vectors, strict=True):
        rows.append(
            (
                chunk["ad_id"],
                chunk["chunk_index"],
                chunk["text"],
                vector.astype(np.float32).tobytes(),
            )
        )

    conn.executemany(
        """
        INSERT OR REPLACE INTO chunks (ad_id, chunk_index, text, vector)
        VALUES (?, ?, ?, ?)
        """,
        rows,
    )
    conn.commit()


def load_chunks(conn: sqlite3.Connection) -> tuple[list[dict], np.ndarray]:
    rows = conn.execute(
        "SELECT ad_id, chunk_index, text, vector FROM chunks"
    ).fetchall()
    chunks = []
    vectors = []
    for row in rows:
        chunks.append(
            {
                "ad_id": row["ad_id"],
                "chunk_index": row["chunk_index"],
                "text": row["text"],
            }
        )
        vectors.append(np.frombuffer(row["vector"], dtype=np.float32))
    return chunks, np.array(vectors)
