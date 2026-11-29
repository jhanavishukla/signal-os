"""
Signal Categorization Service for SignalOS.

Provides deterministic keyword and pattern-based classification of incoming
intelligence signals, mapping them to existing SignalOS industries and topics.
"""
import re
from typing import Dict, Any, List, Optional, Tuple, Set
from dataclasses import dataclass

@dataclass
class CategoryMatch:
    industry_id: int
    industry_slug: str
    industry_name: str
    topic_id: Optional[int]
    topic_slug: Optional[str]
    topic_name: Optional[str]
    confidence: float
    matched_keywords: List[str]
    matched_domains: List[str]

@dataclass
class ClassificationResult:
    primary_industry_id: int
    primary_industry_slug: str
    primary_industry_name: str
    primary_topic_id: Optional[int]
    primary_topic_slug: Optional[str]
    primary_topic_name: Optional[str]
    confidence: float
    is_confident: bool
    matched_categories: List[Dict[str, Any]]
    fallback_used: bool

# Normalization for classification text
_PUNCT_REGEX = re.compile(r"[^\w\s\-\.\+]")
_WHITESPACE_REGEX = re.compile(r"\s+")

def normalize_text_for_classification(text: Optional[str]) -> str:
    """
    Normalizes text for keyword matching:
    - Lowercase
    - Strip apostrophes and special characters
    - Preserve hyphens, periods, and pluses (for terms like eBPF, Web3, C++)
    - Normalize whitespace
    """
    if not text:
        return ""
    text = text.lower()
    text = text.replace("'", "").replace("’", "").replace("`", "")
    text = _PUNCT_REGEX.sub(" ", text)
    text = _WHITESPACE_REGEX.sub(" ", text).strip()
    return text

# Configurable domain rules
# Weight: higher weights for specific multi-word phrases, moderate for specific single words.
# Generic words (like 'tech', 'data', 'code') alone never trigger classification.
DOMAIN_RULES: Dict[str, Dict[str, Any]] = {
    "artificial-intelligence": {
        "industry_id": 1,
        "industry_slug": "artificial-intelligence",
        "industry_name": "Artificial Intelligence",
        "domain_label": "Artificial Intelligence",
        "keywords": {
            # Strong multi-word keywords (weight 2.5 - 3.0)
            "artificial intelligence": 3.0,
            "machine learning": 2.5,
            "neural network": 2.5,
            "neural networks": 2.5,
            "deep learning": 2.5,
            "large language model": 3.0,
            "large language models": 3.0,
            "llm": 2.0,
            "llms": 2.0,
            "foundation model": 2.5,
            "reasoning model": 2.5,
            "reasoning models": 2.5,
            "agentic workflow": 3.0,
            "agentic workflows": 3.0,
            "autonomous agent": 2.5,
            "autonomous agents": 2.5,
            "multi-agent": 2.5,
            "multi agent": 2.5,
            "open weights": 2.5,
            "open-weights": 2.5,
            "speculative decoding": 2.5,
            "chain of thought": 2.5,
            "hugging face": 2.0,
            "huggingface": 2.0,
            "transformer architecture": 2.5,
            "reinforcement learning": 2.5,
            "diffusion model": 2.5,
            "synthetic alignment": 2.5,
            "multimodal robotics": 2.5,
            "computer vision": 2.0,
            "inference compute": 2.0,
            "test-time compute": 2.5,
            "prompt engineering": 2.0,
        },
        "topic_rules": {
            1: {  # agentic-workflows
                "topic_id": 1,
                "topic_slug": "agentic-workflows",
                "topic_name": "Agentic Workflows",
                "keywords": {
                    "agentic workflow": 3.0,
                    "agentic workflows": 3.0,
                    "agentic": 2.5,
                    "multi-agent": 2.5,
                    "multi agent": 2.5,
                    "autonomous agent": 2.5,
                    "autonomous agents": 2.5,
                    "agent coordination": 2.5,
                    "tool use": 2.0,
                    "agent framework": 2.5
                }
            },
            2: {  # reasoning-models
                "topic_id": 2,
                "topic_slug": "reasoning-models",
                "topic_name": "Reasoning Models",
                "keywords": {
                    "reasoning model": 3.0,
                    "reasoning models": 3.0,
                    "deep reasoning": 3.0,
                    "test-time compute": 2.5,
                    "speculative decoding": 2.5,
                    "chain of thought": 2.5,
                    "inference scaling": 2.5,
                    "mathematical reasoning": 2.0
                }
            },
            3: {  # open-weights-llms
                "topic_id": 3,
                "topic_slug": "open-weights-llms",
                "topic_name": "Open-Weights LLMs",
                "keywords": {
                    "open weights": 3.0,
                    "open-weights": 3.0,
                    "open weight": 3.0,
                    "open source llm": 3.0,
                    "open-source llm": 3.0,
                    "hugging face": 2.5,
                    "huggingface": 2.5,
                    "distillation pipeline": 2.0,
                    "open model": 2.0
                }
            },
            4: {  # multimodal-robotics
                "topic_id": 4,
                "topic_slug": "multimodal-robotics",
                "topic_name": "Multi-Modal Robotics",
                "keywords": {
                    "multimodal robotics": 3.5,
                    "robotics": 2.5,
                    "embodied ai": 3.0,
                    "robotic manipulation": 2.5,
                    "vision language action": 3.0,
                    "vla model": 3.0,
                    "humanoid robot": 2.5,
                    "humanoid robots": 2.5
                }
            }
        }
    },
    "cloud-infrastructure": {
        "industry_id": 2,
        "industry_slug": "cloud-infrastructure",
        "industry_name": "Cloud & Distributed Systems",
        "domain_label": "Cloud & Distributed Systems",
        "keywords": {
            "cloud infrastructure": 3.0,
            "distributed systems": 3.0,
            "distributed computing": 2.5,
            "serverless": 2.5,
            "serverless gpu": 3.0,
            "gpu slicing": 3.0,
            "bare metal": 2.5,
            "bare-metal": 2.5,
            "hypervisor": 2.5,
            "ebpf": 3.0,
            "kernel observability": 3.0,
            "webassembly": 2.5,
            "wasm": 2.5,
            "wasm runtime": 3.0,
            "kubernetes": 2.5,
            "k8s": 2.0,
            "microservices": 2.0,
            "cloud native": 2.5,
            "edge computing": 2.0,
            "container runtime": 2.5,
            "service mesh": 2.0,
            "infrastructure as code": 2.0,
            "cold starts": 2.0,
            "cold start": 2.0,
        },
        "topic_rules": {
            5: {  # serverless-gpu
                "topic_id": 5,
                "topic_slug": "serverless-gpu",
                "topic_name": "Serverless GPU Infrastructure",
                "keywords": {
                    "serverless gpu": 3.5,
                    "gpu slicing": 3.0,
                    "gpu virtualization": 3.0,
                    "cold-starts": 2.0,
                    "cold starts": 2.0,
                    "gpu partition": 2.5,
                    "bare-metal gpu": 3.0
                }
            },
            6: {  # ebpf-observability
                "topic_id": 6,
                "topic_slug": "ebpf-observability",
                "topic_name": "eBPF & Kernel Observability",
                "keywords": {
                    "ebpf": 3.5,
                    "kernel observability": 3.0,
                    "kernel tracing": 2.5,
                    "linux kernel": 2.0,
                    "xdp": 2.5,
                    "bpf": 2.0
                }
            },
            7: {  # wasm-runtime
                "topic_id": 7,
                "topic_slug": "wasm-runtime",
                "topic_name": "WebAssembly Runtime",
                "keywords": {
                    "webassembly": 3.0,
                    "wasm": 3.0,
                    "wasm runtime": 3.5,
                    "wasi": 2.5,
                    "wasmtime": 2.5
                }
            }
        }
    },
    "fintech-defi": {
        "industry_id": 3,
        "industry_slug": "fintech-defi",
        "industry_name": "Fintech & Web3 Systems",
        "domain_label": "Fintech & Web3 Systems",
        "keywords": {
            "fintech": 2.5,
            "defi": 2.5,
            "web3": 2.0,
            "settlement rails": 3.0,
            "real-time settlement": 3.0,
            "digital asset": 2.5,
            "digital assets": 2.5,
            "algorithmic trading": 2.5,
            "zero-knowledge audit": 3.0,
            "zk-audit": 3.0,
            "zk rollup": 2.5,
            "zk rollups": 2.5,
            "proof-of-solvency": 3.0,
            "proof of solvency": 3.0,
            "cryptographic audit": 2.5,
            "cryptocurrency": 2.0,
            "crypto custody": 2.5,
            "custodian": 2.0,
            "custodians": 2.0,
            "blockchain": 2.0,
            "smart contract": 2.0,
            "smart contracts": 2.0,
            "payment rails": 2.5,
            "balance sheet verification": 2.5
        },
        "topic_rules": {
            8: {  # real-time-settlement
                "topic_id": 8,
                "topic_slug": "real-time-settlement",
                "topic_name": "Real-time Settlement Rails",
                "keywords": {
                    "real-time settlement": 3.5,
                    "settlement rails": 3.0,
                    "payment settlement": 2.5,
                    "clearing rails": 2.5,
                    "cross-border settlement": 2.5
                }
            },
            9: {  # zk-auditing
                "topic_id": 9,
                "topic_slug": "zk-auditing",
                "topic_name": "Zero-Knowledge Auditing",
                "keywords": {
                    "zero-knowledge audit": 3.5,
                    "zero knowledge audit": 3.5,
                    "zk-auditing": 3.5,
                    "zk audit": 3.5,
                    "proof-of-solvency": 3.0,
                    "proof of solvency": 3.0,
                    "zero-knowledge": 2.5,
                    "zk-proof": 2.5,
                    "zk proof": 2.5
                }
            }
        }
    },
    "biotech-genomics": {
        "industry_id": 4,
        "industry_slug": "biotech-genomics",
        "industry_name": "Biotech & Healthcare Tech",
        "domain_label": "Biotech & Healthcare Tech",
        "keywords": {
            "biotech": 2.5,
            "biotechnology": 2.5,
            "genomics": 3.0,
            "computational biology": 3.0,
            "protein folding": 3.5,
            "alphafold": 3.5,
            "drug synthesis": 3.0,
            "drug discovery": 2.5,
            "genomic sequencing": 3.0,
            "molecular dynamics": 2.5,
            "crispr": 2.5,
            "clinical trials": 2.0,
            "structural biology": 2.5,
            "biomedical": 2.0
        },
        "topic_rules": {
            10: {  # protein-folding
                "topic_id": 10,
                "topic_slug": "protein-folding",
                "topic_name": "Protein Folding & AlphaFold Systems",
                "keywords": {
                    "protein folding": 3.5,
                    "alphafold": 3.5,
                    "protein structure": 3.0,
                    "amino acid": 2.5,
                    "structural biology": 2.5
                }
            }
        }
    }
}

# Cross-cutting domains (from category nav) mapped to primary industries & topics
# E.g. Cybersecurity, Open Source, Startups & Business
CROSS_CUTTING_RULES: Dict[str, Dict[str, Any]] = {
    "cybersecurity": {
        "domain_label": "Cybersecurity",
        "preferred_industry_slug": "cloud-infrastructure",
        "alternate_industry_slug": "fintech-defi",
        "keywords": {
            "cybersecurity": 3.0,
            "vulnerability": 2.5,
            "zero day": 2.5,
            "zero-day": 2.5,
            "malware": 2.5,
            "ransomware": 2.5,
            "cryptographic safety": 2.5,
            "security posture": 2.0,
            "data breach": 2.5,
            "threat intelligence": 2.5,
            "penetration testing": 2.5,
            "firewall": 2.0,
            "infosec": 2.5
        }
    },
    "opensource": {
        "domain_label": "Open Source",
        "preferred_industry_slug": "artificial-intelligence",
        "keywords": {
            "open source": 2.5,
            "open-source": 2.5,
            "open weights": 3.0,
            "open-weights": 3.0,
            "apache 2.0": 2.0,
            "mit license": 2.0,
            "github repository": 2.0
        }
    },
    "startups": {
        "domain_label": "Startups & Business",
        "preferred_industry_slug": "artificial-intelligence",
        "keywords": {
            "series a": 2.5,
            "series b": 2.5,
            "venture capital": 2.5,
            "seed round": 2.5,
            "startup": 2.0,
            "startups": 2.0,
            "valuation": 2.0,
            "ipo": 2.0
        }
    }
}

def _match_keywords_in_text(text: str, keyword_dict: Dict[str, float]) -> Tuple[float, List[str]]:
    """
    Finds exact word/phrase boundary matches in normalized text.
    Returns (total_score, matched_keywords).
    Requires full word/phrase boundaries to avoid false positives (e.g. 'ai' in 'chain').
    """
    if not text:
        return 0.0, []
    
    score = 0.0
    matched = []
    
    for kw, weight in keyword_dict.items():
        pattern = r"(?:\b|_)" + re.escape(kw) + r"(?:\b|_)"
        matches = len(re.findall(pattern, text))
        if matches > 0:
            # Diminishing returns for multiple mentions of the same keyword
            term_score = weight * (1.0 + 0.3 * (matches - 1))
            score += term_score
            matched.append(kw)
            
    return score, matched

def classify_development(
    title: Optional[str] = None,
    summary: Optional[str] = None,
    why_it_matters: Optional[str] = None,
    implications: Optional[str] = None,
    content: Optional[str] = None,
    existing_industry_id: Optional[int] = None,
    existing_topic_id: Optional[int] = None,
    min_confidence_threshold: float = 0.40
) -> ClassificationResult:
    """
    Classifies a development based on text fields and returns a ClassificationResult.
    
    Confidence calculation:
    - Normalizes raw keyword scores into a bounded confidence metric [0.0, 1.0].
    - Considers field weighting (title mentions weighted 2.0x, summary/content 1.0x).
    - Checks for multi-keyword reinforcement (requiring >= 2 distinct keywords or 1 high-weight phrase >= 3.0).
    - If score falls below min_confidence_threshold, flags fallback_used=True and uses safe default.
    """
    # 1. Normalize and weight components
    norm_title = normalize_text_for_classification(title)
    norm_body = normalize_text_for_classification(
        f"{summary or ''} {why_it_matters or ''} {implications or ''} {content or ''}"
    )
    combined_text = f"{norm_title} {norm_body}".strip()

    if not combined_text:
        # Completely empty content
        return ClassificationResult(
            primary_industry_id=existing_industry_id or 1,
            primary_industry_slug="artificial-intelligence",
            primary_industry_name="Artificial Intelligence",
            primary_topic_id=existing_topic_id,
            primary_topic_slug=None,
            primary_topic_name=None,
            confidence=0.0,
            is_confident=False,
            matched_categories=[],
            fallback_used=True
        )

    # 2. Score standard industries
    industry_scores: Dict[str, Dict[str, Any]] = {}

    for slug, config in DOMAIN_RULES.items():
        # Match against title with 2x weight
        title_score, title_matched = _match_keywords_in_text(norm_title, config["keywords"])
        body_score, body_matched = _match_keywords_in_text(norm_body, config["keywords"])
        
        all_matched = list(set(title_matched + body_matched))
        total_raw_score = (title_score * 2.0) + body_score

        # Check topics within this industry
        best_topic = None
        best_topic_score = 0.0
        for topic_id, topic_cfg in config.get("topic_rules", {}).items():
            t_title_score, t_title_matches = _match_keywords_in_text(norm_title, topic_cfg["keywords"])
            t_body_score, t_body_matches = _match_keywords_in_text(norm_body, topic_cfg["keywords"])
            t_score = (t_title_score * 2.0) + t_body_score
            if t_score > best_topic_score and (len(t_title_matches + t_body_matches) > 0):
                best_topic_score = t_score
                best_topic = {
                    "id": topic_cfg["topic_id"],
                    "slug": topic_cfg["topic_slug"],
                    "name": topic_cfg["topic_name"],
                    "matched": list(set(t_title_matches + t_body_matches))
                }

        industry_scores[slug] = {
            "industry_id": config["industry_id"],
            "industry_slug": config["industry_slug"],
            "industry_name": config["industry_name"],
            "raw_score": total_raw_score,
            "matched_keywords": all_matched,
            "best_topic": best_topic,
            "best_topic_score": best_topic_score
        }

    # 3. Score cross-cutting domains (e.g. Cybersecurity)
    for cross_name, cross_cfg in CROSS_CUTTING_RULES.items():
        c_title_score, c_title_matched = _match_keywords_in_text(norm_title, cross_cfg["keywords"])
        c_body_score, c_body_matched = _match_keywords_in_text(norm_body, cross_cfg["keywords"])
        c_matched = list(set(c_title_matched + c_body_matched))
        c_raw = (c_title_score * 2.0) + c_body_score

        if c_raw > 0:
            target_slug = cross_cfg.get("preferred_industry_slug", "cloud-infrastructure")
            # If target industry doesn't have a high score, credit the cross-cutting score
            if target_slug in industry_scores:
                industry_scores[target_slug]["raw_score"] += c_raw * 0.8
                industry_scores[target_slug]["matched_keywords"].extend(c_matched)

    # 4. Filter and compute confidence
    valid_candidates = []
    for slug, info in industry_scores.items():
        raw = info["raw_score"]
        matches = info["matched_keywords"]
        
        # Rule: Avoid single overly generic keyword.
        # Need either >= 2 distinct keyword matches OR 1 match with weight >= 2.5 and raw score >= 3.0.
        has_sufficient_keywords = (len(matches) >= 2) or (raw >= 4.5 and len(matches) >= 1)
        
        if has_sufficient_keywords and raw > 0:
            # Map raw score to confidence [0.0, 1.0] using asymptotic function
            # raw=3 -> ~0.50, raw=6 -> ~0.75, raw=12 -> ~0.90
            conf = round(min(1.0, raw / (raw + 3.0)), 2)
            valid_candidates.append({
                "industry_id": info["industry_id"],
                "industry_slug": info["industry_slug"],
                "industry_name": info["industry_name"],
                "topic_id": info["best_topic"]["id"] if info["best_topic"] else None,
                "topic_slug": info["best_topic"]["slug"] if info["best_topic"] else None,
                "topic_name": info["best_topic"]["name"] if info["best_topic"] else None,
                "confidence": conf,
                "raw_score": raw,
                "matched_keywords": matches
            })

    # Sort candidates by confidence descending
    valid_candidates.sort(key=lambda x: (x["confidence"], x["raw_score"]), reverse=True)

    # 5. Determine primary classification
    if valid_candidates and valid_candidates[0]["confidence"] >= min_confidence_threshold:
        primary = valid_candidates[0]
        return ClassificationResult(
            primary_industry_id=primary["industry_id"],
            primary_industry_slug=primary["industry_slug"],
            primary_industry_name=primary["industry_name"],
            primary_topic_id=primary["topic_id"],
            primary_topic_slug=primary["topic_slug"],
            primary_topic_name=primary["topic_name"],
            confidence=primary["confidence"],
            is_confident=True,
            matched_categories=[
                {
                    "industry_id": c["industry_id"],
                    "industry_name": c["industry_name"],
                    "topic_id": c["topic_id"],
                    "topic_name": c["topic_name"],
                    "confidence": c["confidence"],
                    "matched_keywords": c["matched_keywords"]
                }
                for c in valid_candidates
            ],
            fallback_used=False
        )

    # Fallback when ambiguous or insufficient keywords
    fallback_ind_id = existing_industry_id if existing_industry_id is not None else 1
    # Look up slug/name for fallback
    fallback_slug = "artificial-intelligence"
    fallback_name = "Artificial Intelligence"
    for slug, cfg in DOMAIN_RULES.items():
        if cfg["industry_id"] == fallback_ind_id:
            fallback_slug = cfg["industry_slug"]
            fallback_name = cfg["industry_name"]
            break

    return ClassificationResult(
        primary_industry_id=fallback_ind_id,
        primary_industry_slug=fallback_slug,
        primary_industry_name=fallback_name,
        primary_topic_id=existing_topic_id,
        primary_topic_slug=None,
        primary_topic_name=None,
        confidence=valid_candidates[0]["confidence"] if valid_candidates else 0.0,
        is_confident=False,
        matched_categories=[
            {
                "industry_id": c["industry_id"],
                "industry_name": c["industry_name"],
                "topic_id": c["topic_id"],
                "topic_name": c["topic_name"],
                "confidence": c["confidence"],
                "matched_keywords": c["matched_keywords"]
            }
            for c in valid_candidates
        ],
        fallback_used=True
    )
