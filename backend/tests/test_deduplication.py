import pytest
from app.core.sqlite_db import init_db, seed_db, get_connection
from app.services.deduplication import canonicalize_url, normalize_title, compute_title_similarity, check_for_duplicate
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
# 1. Exact duplicate URLs (with and without tracking params & fragments)
# -------------------------------------------------------------
def test_exact_duplicate_urls_and_tracking_params():
    url1 = "https://techcrunch.com/2026/05/10/ai-agent-breakthrough?utm_source=twitter&utm_medium=social#section-3"
    url2 = "https://TECHCRUNCH.COM/2026/05/10/ai-agent-breakthrough/?ref=newsletter"

    canon1 = canonicalize_url(url1)
    canon2 = canonicalize_url(url2)
    assert canon1 == canon2
    assert "utm_source" not in canon1
    assert "section-3" not in canon1

    # Ingest signal A
    res1 = ingest_development({
        "title": "Autonomous Coordination Protocol Released",
        "summary": "Protocol standardized across major platforms.",
        "why_it_matters": "Enables multi-agent communication.",
        "industry_id": 1,
        "source_name": "TechCrunch",
        "source_url": url1
    })
    assert res1["status"] == "created"
    first_id = res1["id"]

    # Ingest signal with duplicate canonical URL
    res2 = ingest_development({
        "title": "Different Headline for the Same Protocol Link",
        "summary": "Protocol standardized.",
        "why_it_matters": "Enables multi-agent communication.",
        "industry_id": 1,
        "source_name": "TechCrunch Mobile",
        "source_url": url2
    })
    assert res2["status"] == "duplicate_merged"
    assert res2["matched_id"] == first_id
    assert res2["match_reason"] == "canonical_url_match"

# -------------------------------------------------------------
# 2. Duplicate titles with different casing
# -------------------------------------------------------------
def test_duplicate_titles_with_different_casing():
    title_lower = "quantum annealer achieves commercial algorithmic speedup"
    title_mixed = "Quantum Annealer Achieves Commercial Algorithmic Speedup"
    title_upper = "QUANTUM ANNEALER ACHIEVES COMMERCIAL ALGORITHMIC SPEEDUP"

    assert normalize_title(title_lower) == normalize_title(title_mixed) == normalize_title(title_upper)

    res1 = ingest_development({
        "title": title_mixed,
        "summary": "Quantum annealer breakthrough.",
        "why_it_matters": "Speedup on optimization problems.",
        "industry_id": 2,
        "source_name": "Science Review",
        "source_url": "https://example.com/quantum-annealer-v1"
    })
    assert res1["status"] == "created"

    res2 = ingest_development({
        "title": title_upper,
        "summary": "Quantum annealer breakthrough reported in upper case.",
        "why_it_matters": "Speedup on optimization problems.",
        "industry_id": 2,
        "source_name": "Tech Weekly",
        "source_url": "https://different-outlet.org/quantum-speedup"
    })
    assert res2["status"] == "duplicate_merged"
    assert res2["matched_id"] == res1["id"]
    assert res2["match_reason"] == "exact_normalized_title_match"

# -------------------------------------------------------------
# 3. Duplicate titles with punctuation differences
# -------------------------------------------------------------
def test_duplicate_titles_with_punctuation_differences():
    title_a = "Nvidia’s Next-Gen Architecture: 50% Latency Cut — Report"
    title_b = "Nvidias Next Gen Architecture 50% Latency Cut Report"

    norm_a = normalize_title(title_a)
    norm_b = normalize_title(title_b)
    assert norm_a == norm_b

    res1 = ingest_development({
        "title": title_a,
        "summary": "Report on latency reduction.",
        "why_it_matters": "Lower inference cost.",
        "industry_id": 2,
        "source_name": "Chip Insider",
        "source_url": "https://chipinsider.com/latency-cut"
    })
    assert res1["status"] == "created"

    res2 = ingest_development({
        "title": title_b,
        "summary": "Report on latency reduction variant.",
        "why_it_matters": "Lower inference cost.",
        "industry_id": 2,
        "source_name": "Hardware Hub",
        "source_url": "https://hardwarehub.io/latency-cut-article"
    })
    assert res2["status"] == "duplicate_merged"
    assert res2["matched_id"] == res1["id"]

# -------------------------------------------------------------
# 4. Near-duplicate titles
# -------------------------------------------------------------
def test_near_duplicate_titles():
    title_orig = "OpenAI Releases Frontier Speculative Decoding Inference Framework"
    title_near = "OpenAI Releases Frontier Speculative Decoding Framework for Fast Inference"

    sim = compute_title_similarity(title_orig, title_near)
    assert sim >= 0.70

    res1 = ingest_development({
        "title": title_orig,
        "summary": "New decoding framework released.",
        "why_it_matters": "Speeds up token throughput.",
        "industry_id": 1,
        "source_name": "AI Daily",
        "source_url": "https://aidaily.org/openai-framework"
    })
    assert res1["status"] == "created"

    res2 = ingest_development({
        "title": title_near,
        "summary": "A secondary report covering the same speculative decoding release.",
        "why_it_matters": "Boosts inference throughput.",
        "industry_id": 1,
        "source_name": "VentureBeat",
        "source_url": "https://venturebeat.com/ai/openai-fast-speculative-decoding"
    })
    assert res2["status"] == "duplicate_merged"
    assert res2["matched_id"] == res1["id"]
    assert "near_duplicate_title_similarity" in res2["match_reason"]

# -------------------------------------------------------------
# 5. Two completely unrelated developments
# -------------------------------------------------------------
def test_unrelated_developments():
    res1 = ingest_development({
        "title": "Major Breakthrough in CRISPR Gene Editing for Sickle Cell Treatment",
        "summary": "Clinical trial demonstrates durable therapeutic response.",
        "why_it_matters": "Permanent cure potential without recurring hospitalizations.",
        "industry_id": 4,
        "source_name": "Genomics Today",
        "source_url": "https://genomics.org/crispr-trial"
    })
    assert res1["status"] == "created"

    res2 = ingest_development({
        "title": "Decentralized Settlement Layer Cuts Cross-Border Remittance Fees by 90%",
        "summary": "Liquidity protocol establishes zero-slippage currency swaps.",
        "why_it_matters": "Disrupts legacy banking wire systems.",
        "industry_id": 3,
        "source_name": "Fintech Global",
        "source_url": "https://fintechglobal.com/remittance-layer"
    })
    assert res2["status"] == "created"
    assert res1["id"] != res2["id"]

# -------------------------------------------------------------
# 6. Multiple sources reporting the same development (Source aggregation)
# -------------------------------------------------------------
def test_multiple_sources_reporting_same_development():
    headline = "Kubernetes 1.34 Introduces Native Dynamic Resource Allocation for Accelerators"
    
    # Source 1: CNCF Blog
    res1 = ingest_development({
        "title": headline,
        "summary": "CNCF announces general availability of Dynamic Resource Allocation.",
        "why_it_matters": "GPU workloads scheduled without bespoke device plugins.",
        "implications": "Streamlines AI cluster management.",
        "industry_id": 2,
        "source_name": "CNCF Blog",
        "source_url": "https://cncf.io/blog/k8s-134-dra",
        "importance_score": 8.0,
        "relevance_score": 8.2
    })
    assert res1["status"] == "created"
    dev_id = res1["id"]

    # Source 2: The New Stack (with higher importance and broader implications)
    res2 = ingest_development({
        "title": headline,
        "summary": "The New Stack analysis of Kubernetes DRA rollout.",
        "why_it_matters": "GPU workloads scheduled without bespoke device plugins.",
        "implications": "Streamlines AI cluster management and eliminates node-level contention in enterprise datacenters.",
        "industry_id": 2,
        "source_name": "The New Stack",
        "source_url": "https://thenewstack.io/kubernetes-1-34-dra-gpus",
        "importance_score": 8.9,
        "relevance_score": 8.7
    })
    assert res2["status"] == "duplicate_merged"
    assert res2["matched_id"] == dev_id
    assert res2["secondary_source_added"] is True

    # Verify database state: 1 entry, 2 sources recorded, upgraded implications & score
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM intelligence_developments WHERE id = ?", (dev_id,))
    row = dict(cursor.fetchone())
    assert row["importance_score"] == 8.9
    assert "eliminates node-level contention" in row["implications"]

    cursor.execute("SELECT * FROM development_sources WHERE development_id = ?", (dev_id,))
    sources = cursor.fetchall()
    conn.close()
    assert len(sources) == 2
    source_names = [s["source_name"] for s in sources]
    assert "CNCF Blog" in source_names
    assert "The New Stack" in source_names

# -------------------------------------------------------------
# 7. Repeated ingestion of the same signal (Idempotency)
# -------------------------------------------------------------
def test_repeated_ingestion_idempotence():
    signal_payload = {
        "title": "Zero-Knowledge Rollup Finality Engine Deployed on Mainnet",
        "summary": "Validity proofs achieve sub-second finality confirmation.",
        "why_it_matters": "Enables high-frequency decentralized orderbooks.",
        "industry_id": 3,
        "source_name": "DeFi Pulse",
        "source_url": "https://defipulse.com/zk-finality-mainnet"
    }

    # First ingestion
    first_res = ingest_development(signal_payload)
    assert first_res["status"] == "created"
    record_id = first_res["id"]

    # Re-ingest exact same payload multiple times
    for _ in range(3):
        repeat_res = ingest_development(signal_payload)
        assert repeat_res["status"] == "duplicate_merged"
        assert repeat_res["matched_id"] == record_id
        # Source was already added, should not create duplicate source entries
        assert repeat_res["secondary_source_added"] is False

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) as cnt FROM intelligence_developments WHERE title = ?", (signal_payload["title"],))
    count = cursor.fetchone()["cnt"]
    cursor.execute("SELECT COUNT(*) as src_cnt FROM development_sources WHERE development_id = ?", (record_id,))
    src_count = cursor.fetchone()["src_cnt"]
    conn.close()

    assert count == 1
    assert src_count == 1
