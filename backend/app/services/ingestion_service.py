import json
from typing import Dict, Any, List, Optional
from datetime import datetime
from app.core.sqlite_db import get_connection
from app.services.deduplication import check_for_duplicate, canonicalize_url

def ingest_development(data: Dict[str, Any], similarity_threshold: float = 0.70) -> Dict[str, Any]:
    """
    Ingests a development while checking for duplicates against all existing records.
    
    If duplicate detected:
    - Retains the existing record.
    - Appends the new source to development_sources (if not already recorded).
    - Updates fields if the new candidate contains more comprehensive text or higher metrics.
    - Returns status 'duplicate_merged' with the matched record ID.
    
    If unique:
    - Inserts a new development into intelligence_developments.
    - Adds the primary source to development_sources.
    - Returns status 'created' with the new record ID.
    """
    conn = get_connection()
    cursor = conn.cursor()

    # 1. Fetch existing developments
    cursor.execute("""
    SELECT id, title, summary, why_it_matters, implications, source_name, source_url, importance_score, relevance_score
    FROM intelligence_developments
    """)
    existing_rows = cursor.fetchall()
    existing_list = [dict(row) for row in existing_rows]

    # 2. Check for duplicate
    dup_result = check_for_duplicate(data, existing_list, similarity_threshold=similarity_threshold)

    if dup_result.is_duplicate and dup_result.matched_id is not None:
        matched_id = dup_result.matched_id

        # Retrieve current matched record
        cursor.execute("SELECT * FROM intelligence_developments WHERE id = ?", (matched_id,))
        matched_row = dict(cursor.fetchone())

        # Check existing sources for this development
        cursor.execute("SELECT source_url FROM development_sources WHERE development_id = ?", (matched_id,))
        existing_sources = {canonicalize_url(r["source_url"]) for r in cursor.fetchall()}
        existing_sources.add(canonicalize_url(matched_row["source_url"]))

        cand_url = canonicalize_url(data.get("source_url", ""))
        source_added = False
        if cand_url and cand_url not in existing_sources:
            cursor.execute("""
            INSERT INTO development_sources (development_id, source_name, source_url, published_at)
            VALUES (?, ?, ?, ?)
            """, (
                matched_id,
                data.get("source_name", "Secondary Source"),
                data.get("source_url", ""),
                data.get("published_at", datetime.utcnow().isoformat())
            ))
            source_added = True

        # Keep the most complete and useful signal representation
        updates = []
        params = []

        # If candidate has longer/more detailed implications and existing was empty/shorter
        cand_implications = data.get("implications") or ""
        curr_implications = matched_row.get("implications") or ""
        if len(cand_implications) > len(curr_implications):
            updates.append("implications = ?")
            params.append(cand_implications)

        # If candidate has higher importance or relevance score, update accordingly
        cand_importance = float(data.get("importance_score") or 0.0)
        if cand_importance > float(matched_row.get("importance_score") or 0.0):
            updates.append("importance_score = ?")
            params.append(cand_importance)

        cand_relevance = float(data.get("relevance_score") or 0.0)
        if cand_relevance > float(matched_row.get("relevance_score") or 0.0):
            updates.append("relevance_score = ?")
            params.append(cand_relevance)

        if updates:
            params.append(matched_id)
            cursor.execute(f"UPDATE intelligence_developments SET {', '.join(updates)} WHERE id = ?", tuple(params))

        conn.commit()
        conn.close()

        return {
            "status": "duplicate_merged",
            "matched_id": matched_id,
            "match_reason": dup_result.match_reason,
            "similarity": dup_result.similarity,
            "secondary_source_added": source_added,
            "message": f"Signal duplicate identified ({dup_result.match_reason}). Sources consolidated into signal #{matched_id}."
        }

    # 3. Insert unique development
    pub_at = data.get("published_at") or datetime.utcnow().isoformat()
    cursor.execute("""
    INSERT INTO intelligence_developments 
    (title, summary, why_it_matters, implications, industry_id, topic_id, source_name, source_url, published_at, importance_score, relevance_score, sentiment, status)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data["title"],
        data["summary"],
        data["why_it_matters"],
        data.get("implications"),
        data.get("industry_id", 1),
        data.get("topic_id"),
        data.get("source_name", "Primary Source"),
        data.get("source_url", ""),
        pub_at,
        data.get("importance_score", 7.5),
        data.get("relevance_score", 8.0),
        data.get("sentiment", "neutral"),
        data.get("status", "verified")
    ))
    new_id = cursor.lastrowid

    # Record primary source in development_sources table as well
    cursor.execute("""
    INSERT INTO development_sources (development_id, source_name, source_url, published_at)
    VALUES (?, ?, ?, ?)
    """, (
        new_id,
        data.get("source_name", "Primary Source"),
        data.get("source_url", ""),
        pub_at
    ))

    conn.commit()
    conn.close()

    return {
        "status": "created",
        "id": new_id,
        "message": f"New unique intelligence signal #{new_id} ingested successfully."
    }
