import json
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
from app.core.sqlite_db import get_connection
from app.services.deduplication import check_for_duplicate, canonicalize_url
from app.services.categorization import classify_development

def ingest_development(data: Dict[str, Any], similarity_threshold: float = 0.70) -> Dict[str, Any]:
    """
    Ingests a development while checking for duplicates against all existing records
    and automatically classifying into relevant industries and topics.
    
    Categorization logic:
    - Runs automatic classification on title, summary, why_it_matters, implications, content.
    - If manual industry_id is explicitly provided and valid, it is preserved unless
      the caller left it unset or defaulted, or if classification provides a high-confidence match.
    - If no topic_id is provided, automatically assigns the classified topic.
    - Preserves existing manual categories if incoming prediction has low confidence.
    
    If duplicate detected:
    - Retains the existing record.
    - Appends the new source to development_sources (if not already recorded).
    - Updates fields if the new candidate contains more comprehensive text or higher metrics.
    - Returns status 'duplicate_merged' with the matched record ID and classification metadata.
    
    If unique:
    - Inserts a new development into intelligence_developments with classified industry and topic.
    - Adds the primary source to development_sources.
    - Returns status 'created' with the new record ID and classification details.
    """
    conn = get_connection()
    cursor = conn.cursor()

    # 1. Run automatic categorization
    user_provided_industry = data.get("industry_id")
    user_provided_topic = data.get("topic_id")
    
    classification = classify_development(
        title=data.get("title"),
        summary=data.get("summary"),
        why_it_matters=data.get("why_it_matters"),
        implications=data.get("implications"),
        content=data.get("content"),
        existing_industry_id=user_provided_industry,
        existing_topic_id=user_provided_topic
    )

    # Determine final industry_id and topic_id
    # Rule: If caller provided a specific industry_id (e.g. manual assignment), preserve it
    # unless classification is confident and caller did not provide one.
    if user_provided_industry is not None:
        final_industry_id = user_provided_industry
    elif classification.is_confident:
        final_industry_id = classification.primary_industry_id
    else:
        final_industry_id = classification.primary_industry_id or 1

    if user_provided_topic is not None:
        final_topic_id = user_provided_topic
    elif classification.is_confident and classification.primary_topic_id is not None:
        final_topic_id = classification.primary_topic_id
    else:
        final_topic_id = None

    # 2. Fetch existing developments for deduplication
    cursor.execute("""
    SELECT id, title, summary, why_it_matters, implications, source_name, source_url, importance_score, relevance_score
    FROM intelligence_developments
    """)
    existing_rows = cursor.fetchall()
    existing_list = [dict(row) for row in existing_rows]

    # 3. Check for duplicate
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
                data.get("published_at", datetime.now(timezone.utc).isoformat())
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

        # If existing record has no topic and classification identified one with high confidence
        if not matched_row.get("topic_id") and final_topic_id:
            updates.append("topic_id = ?")
            params.append(final_topic_id)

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
            "classification": {
                "industry_id": final_industry_id,
                "topic_id": final_topic_id,
                "confidence": classification.confidence,
                "matched_categories": classification.matched_categories,
                "fallback_used": classification.fallback_used
            },
            "message": f"Signal duplicate identified ({dup_result.match_reason}). Sources consolidated into signal #{matched_id}."
        }

    # 4. Insert unique development
    pub_at = data.get("published_at") or datetime.now(timezone.utc).isoformat()
    cursor.execute("""
    INSERT INTO intelligence_developments 
    (title, summary, why_it_matters, implications, industry_id, topic_id, source_name, source_url, published_at, importance_score, relevance_score, sentiment, status)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data["title"],
        data["summary"],
        data["why_it_matters"],
        data.get("implications"),
        final_industry_id,
        final_topic_id,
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
        "classification": {
            "industry_id": final_industry_id,
            "topic_id": final_topic_id,
            "confidence": classification.confidence,
            "matched_categories": classification.matched_categories,
            "fallback_used": classification.fallback_used
        },
        "message": f"New unique intelligence signal #{new_id} ingested and classified successfully."
    }
