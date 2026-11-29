import pytest
from app.core.sqlite_db import init_db, seed_db, get_connection
from app.services.categorization import (
    classify_development,
    normalize_text_for_classification,
    ClassificationResult
)
from app.services.ingestion_service import ingest_development

@pytest.fixture(autouse=True)
def setup_test_db():
    conn = get_connection()
    cursor = conn.cursor()
    # Clean up non-seed developments (keep seed items 1 to 5)
    cursor.execute("DELETE FROM development_sources WHERE development_id > 5")
    cursor.execute("DELETE FROM intelligence_developments WHERE id > 5")
    conn.commit()
    conn.close()
    init_db()
    seed_db()

# -------------------------------------------------------------
# 1. Clear AI-related development
# -------------------------------------------------------------
def test_clear_ai_related_development():
    res = classify_development(
        title="Breakthrough in Multi-Agent Autonomous Workflows Released",
        summary="A new framework coordinates large language models with specialized agentic workflows.",
        why_it_matters="Reduces friction in tool use and multi-agent systems."
    )
    assert res.is_confident is True
    assert res.primary_industry_id == 1  # Artificial Intelligence
    assert res.primary_industry_slug == "artificial-intelligence"
    assert res.primary_topic_id == 1      # Agentic Workflows
    assert res.confidence >= 0.70
    assert not res.fallback_used

# -------------------------------------------------------------
# 2. Cybersecurity development
# -------------------------------------------------------------
def test_cybersecurity_development():
    res = classify_development(
        title="Zero-Day Vulnerability Discovered in Cloud Hypervisor Kernel",
        summary="A critical security threat intelligence bulletin highlights malware and zero day exploits affecting infrastructure.",
        why_it_matters="Requires urgent cryptographic safety and firewall mitigation."
    )
    assert res.is_confident is True
    # Cybersecurity maps to cloud-infrastructure (industry 2) in SignalOS
    assert res.primary_industry_id == 2
    assert res.confidence >= 0.60
    assert not res.fallback_used

# -------------------------------------------------------------
# 3. Finance-related development
# -------------------------------------------------------------
def test_finance_related_development():
    res = classify_development(
        title="Real-Time Settlement Rails Deployed for Algorithmic Trading Systems",
        summary="New digital assets clearing platform enables real-time settlement across institutional custodians.",
        why_it_matters="Drastically accelerates liquidity and automated payment rails."
    )
    assert res.is_confident is True
    assert res.primary_industry_id == 3  # Fintech & Web3 Systems
    assert res.primary_topic_id == 8      # Real-time Settlement Rails
    assert res.confidence >= 0.70
    assert not res.fallback_used

# -------------------------------------------------------------
# 4. Multiple relevant categories
# -------------------------------------------------------------
def test_multiple_relevant_categories():
    # A development that spans both AI and Cloud Infrastructure
    res = classify_development(
        title="Serverless GPU Slicing Optimized for Distributed Reasoning Models",
        summary="Cloud infrastructure hypervisor partitions GPUs to serve large language models with low latency cold starts.",
        why_it_matters="Bridges cloud computing and deep learning inference."
    )
    assert res.is_confident is True
    assert len(res.matched_categories) >= 2
    industry_ids = {c["industry_id"] for c in res.matched_categories}
    assert 1 in industry_ids  # Artificial Intelligence
    assert 2 in industry_ids  # Cloud & Distributed Systems

# -------------------------------------------------------------
# 5. Ambiguous development
# -------------------------------------------------------------
def test_ambiguous_development():
    res = classify_development(
        title="Executive Leadership Reorganization Announced",
        summary="The board has finalized transitions for the upcoming fiscal quarter.",
        why_it_matters="General organizational management update."
    )
    assert res.is_confident is False
    assert res.fallback_used is True
    assert res.confidence < 0.40

# -------------------------------------------------------------
# 6. Missing summary or content
# -------------------------------------------------------------
def test_missing_summary_or_content():
    # Only a title with strong signals
    res1 = classify_development(
        title="Next-Gen AlphaFold Protein Folding Architecture Benchmark",
        summary=None,
        why_it_matters=None
    )
    assert res1.is_confident is True
    assert res1.primary_industry_id == 4  # Biotech & Healthcare Tech
    assert res1.primary_topic_id == 10     # Protein Folding

    # Completely empty
    res2 = classify_development(title="", summary="", why_it_matters="")
    assert res2.is_confident is False
    assert res2.fallback_used is True
    assert res2.confidence == 0.0

# -------------------------------------------------------------
# 7. Unrelated keywords (avoid false positives on single generic words)
# -------------------------------------------------------------
def test_unrelated_generic_keywords():
    res = classify_development(
        title="Standard Annual Office Lease Agreement Signed in Chicago",
        summary="Building management confirmed standard terms for office space operations.",
        why_it_matters="Operational logistics."
    )
    assert res.is_confident is False
    assert res.fallback_used is True

# -------------------------------------------------------------
# 8. Existing manual category preservation
# -------------------------------------------------------------
def test_existing_manual_category_preservation():
    # Ingest with an explicit manual industry (e.g., industry 4 Biotech),
    # even if text is somewhat ambiguous or caller specifically designated it
    dev_data = {
        "title": "Corporate Biotech Initiative Quarterly Review",
        "summary": "General quarterly briefing without deep terminology.",
        "why_it_matters": "Internal operations.",
        "industry_id": 4,  # Manually assigned Biotech
        "topic_id": 10,
        "source_name": "Internal Bio",
        "source_url": "https://biointernal.org/review-q3"
    }
    res = ingest_development(dev_data)
    assert res["status"] == "created"
    assert res["classification"]["industry_id"] == 4
    assert res["classification"]["topic_id"] == 10

    # Verify stored in DB
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT industry_id, topic_id FROM intelligence_developments WHERE id = ?", (res["id"],))
    row = cursor.fetchone()
    assert row["industry_id"] == 4
    assert row["topic_id"] == 10
    conn.close()

# -------------------------------------------------------------
# 9. Integration with ingestion and deduplication
# -------------------------------------------------------------
def test_integration_with_ingestion_and_deduplication():
    # 1. Ingest brand new development without industry/topic specified
    res1 = ingest_development({
        "title": "WebAssembly Runtime and WASI Breakthrough for Distributed Edge Systems",
        "summary": "A new wasm runtime enables ultra-fast microservices in cloud infrastructure.",
        "why_it_matters": "Improves edge computing portability.",
        "source_name": "Wasm Weekly",
        "source_url": "https://wasmweekly.org/edge-breakthrough"
    })
    assert res1["status"] == "created"
    assert res1["classification"]["industry_id"] == 2  # Cloud Infrastructure
    assert res1["classification"]["topic_id"] == 7     # WebAssembly Runtime
    dev_id = res1["id"]

    # Verify saved in database
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT industry_id, topic_id, source_url FROM intelligence_developments WHERE id = ?", (dev_id,))
    row = cursor.fetchone()
    assert row["industry_id"] == 2
    assert row["topic_id"] == 7
    conn.close()

    # 2. Ingest duplicate of the same development from a second source
    res2 = ingest_development({
        "title": "WebAssembly Runtime and WASI Breakthrough for Distributed Edge Systems",
        "summary": "A new wasm runtime enables ultra-fast microservices in cloud infrastructure with added details.",
        "why_it_matters": "Improves edge computing portability.",
        "implications": "Broader edge adoption expected in upcoming quarters.",
        "source_name": "Edge News",
        "source_url": "https://edgenews.io/wasm-breakthrough-analysis"
    })
    assert res2["status"] == "duplicate_merged"
    assert res2["matched_id"] == dev_id
    assert res2["secondary_source_added"] is True
    # Deduplication and idempotency remain intact
