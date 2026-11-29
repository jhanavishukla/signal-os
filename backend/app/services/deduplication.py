import re
import string
import urllib.parse
from typing import Set, Tuple, List, Optional, Dict, Any

# Standard tracking and marketing query parameters to remove
TRACKING_PARAMS: Set[str] = {
    "utm_source",
    "utm_medium",
    "utm_campaign",
    "utm_term",
    "utm_content",
    "utm_id",
    "gclid",
    "fbclid",
    "msclkid",
    "ref",
    "ref_src",
    "source",
    "feature",
    "platform",
    "spm",
    "at_medium",
    "at_campaign",
}

def canonicalize_url(url: str) -> str:
    """
    Normalizes a URL by:
    - Stripping leading and trailing whitespace
    - Lowercasing the scheme and netloc (domain)
    - Removing standard tracking/marketing query parameters
    - Sorting remaining query parameters
    - Stripping trailing slash and fragments
    """
    if not url:
        return ""
    
    url = url.strip()
    try:
        parsed = urllib.parse.urlsplit(url)
    except Exception:
        return url.strip().lower()

    scheme = parsed.scheme.lower()
    netloc = parsed.netloc.lower()
    # Remove default ports (80 for http, 443 for https)
    if scheme == "http" and netloc.endswith(":80"):
        netloc = netloc[:-3]
    elif scheme == "https" and netloc.endswith(":443"):
        netloc = netloc[:-4]

    path = parsed.path
    if path.endswith("/") and len(path) > 1:
        path = path.rstrip("/")

    # Filter and sort query params
    query_params = urllib.parse.parse_qsl(parsed.query, keep_blank_values=True)
    clean_params = [
        (k, v) for k, v in query_params if k.lower() not in TRACKING_PARAMS
    ]
    clean_params.sort(key=lambda x: x[0])
    query = urllib.parse.urlencode(clean_params)

    # Exclude fragment (#)
    return urllib.parse.urlunsplit((scheme, netloc, path, query, ""))

def normalize_title(title: str) -> str:
    """
    Normalizes a title by:
    - Lowercasing
    - Stripping apostrophes/contractions so 'nvidia’s' -> 'nvidias'
    - Removing punctuation and special symbols
    - Normalizing all consecutive whitespace to single spaces
    """
    if not title:
        return ""
    
    normalized = title.lower()
    # Strip apostrophes directly to keep word stems together (nvidia's -> nvidias)
    for apos in ["'", "’", "`"]:
        normalized = normalized.replace(apos, "")
    
    # Replace other punctuation with spaces
    for ch in string.punctuation + "“”‘’—–":
        normalized = normalized.replace(ch, " ")
    
    # Replace multiple whitespace
    normalized = re.sub(r"\s+", " ", normalized).strip()
    return normalized

def _get_shingles(text: str) -> Set[str]:
    """
    Generates word unigrams and character n-grams to capture
    both phrasing overlap and word order robustness.
    """
    words = text.split()
    tokens = set(words)
    # Add bigrams if enough words
    if len(words) >= 2:
        for i in range(len(words) - 1):
            tokens.add(f"{words[i]} {words[i+1]}")
    return tokens

def compute_title_similarity(title_a: str, title_b: str) -> float:
    """
    Computes a hybrid token-overlap similarity between normalized titles:
    Dice-Sorensen coefficient over unigrams and bigrams.
    Returns a score between 0.0 and 1.0.
    """
    norm_a = normalize_title(title_a)
    norm_b = normalize_title(title_b)

    if norm_a == norm_b:
        return 1.0
    if not norm_a or not norm_b:
        return 0.0

    shingles_a = _get_shingles(norm_a)
    shingles_b = _get_shingles(norm_b)

    intersection = shingles_a.intersection(shingles_b)
    total_len = len(shingles_a) + len(shingles_b)

    if total_len == 0:
        return 0.0

    return (2.0 * len(intersection)) / total_len

class DuplicateCheckResult:
    def __init__(self, is_duplicate: bool, matched_id: Optional[int] = None, match_reason: Optional[str] = None, similarity: float = 0.0):
        self.is_duplicate = is_duplicate
        self.matched_id = matched_id
        self.match_reason = match_reason
        self.similarity = similarity

def check_for_duplicate(
    candidate: Dict[str, Any],
    existing_records: List[Dict[str, Any]],
    similarity_threshold: float = 0.70
) -> DuplicateCheckResult:
    """
    Evaluates whether a candidate development is a duplicate of any existing record.
    Checks:
    1. Canonical URL match (Exact match)
    2. Normalized Title match (Exact match)
    3. Near-duplicate Title similarity (threshold >= 0.70)
    """
    cand_url = canonicalize_url(candidate.get("source_url", ""))
    cand_title = normalize_title(candidate.get("title", ""))

    for record in existing_records:
        rec_id = record.get("id")
        rec_url = canonicalize_url(record.get("source_url", ""))
        rec_title = normalize_title(record.get("title", ""))

        # 1. URL Canonical Match
        if cand_url and rec_url and cand_url == rec_url:
            return DuplicateCheckResult(
                is_duplicate=True,
                matched_id=rec_id,
                match_reason="canonical_url_match",
                similarity=1.0
            )

        # 2. Normalized Title Exact Match
        if cand_title and rec_title and cand_title == rec_title:
            return DuplicateCheckResult(
                is_duplicate=True,
                matched_id=rec_id,
                match_reason="exact_normalized_title_match",
                similarity=1.0
            )

        # 3. Near-duplicate Title Similarity
        sim = compute_title_similarity(candidate.get("title", ""), record.get("title", ""))
        if sim >= similarity_threshold:
            return DuplicateCheckResult(
                is_duplicate=True,
                matched_id=rec_id,
                match_reason=f"near_duplicate_title_similarity_{sim:.2f}",
                similarity=sim
            )

    return DuplicateCheckResult(is_duplicate=False)
