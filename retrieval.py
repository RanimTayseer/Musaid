
import json
import re
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# ==================================================
# 1. Project Paths
# ==================================================

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = (
    BASE_DIR
    / "musaid-data-pack"
    / "musaid-data-pack"
)

KB_DIR = DATA_DIR / "kb"
MANIFEST_FILE = KB_DIR / "kb_manifest.json"
MIN_RELEVANCE_SCORE = 0.05

# ==================================================
# 2. Arabic-English Synonyms
# ==================================================


ARABIC_SYNONYMS = {
    "كلمة المرور": "password",
    "كلمة": "password",
    "المرور": "password",
    "صلاحية": "expiry expiration validity valid",
    "مدة": "duration period how long",
    "كم": "how many how long",
    "لابتوب": "laptop computer",
    "جديد": "new replacement",
    "طلب": "request",
    "اعادة": "reset",
    "إعادة": "reset",
    "نسيت": "forgot",
}


QUERY_HINTS = {
    "password expiry duration period validity how long":
        ["password expires", "ninety days", "password expiration policy"],

    "laptop request new computer":
        ["requesting a new laptop", "laptop replacement cycle"],
}

# ==================================================
# 3. Text Normalization
# ==================================================

def normalize_text(text):
    text = text.lower()

    # Remove punctuation and special characters
    text = re.sub(r"[^\w\s]", " ", text)

    # Remove extra spaces
    text = re.sub(r"\s+", " ", text).strip()

    return text


# ==================================================
# 4. Query Expansion
# ==================================================


def expand_query(query):
    expanded_terms = [query]
    normalized_query = normalize_text(query)

    for arabic_term, english_terms in ARABIC_SYNONYMS.items():
        if normalize_text(arabic_term) in normalized_query:
            expanded_terms.append(english_terms)

    if "صلاحية" in normalized_query and "كلمة" in normalized_query:
        expanded_terms.extend(QUERY_HINTS[
            "password expiry duration period validity how long"
        ])

    if "لابتوب" in normalized_query:
        expanded_terms.extend(QUERY_HINTS[
            "laptop request new computer"
        ])

    return " ".join(expanded_terms)


# ==================================================
# 5. Load Knowledge Base
# ==================================================

def load_knowledge_base():

    if not MANIFEST_FILE.exists():
        raise FileNotFoundError(
            f"Knowledge base manifest not found: {MANIFEST_FILE}"
        )

    with MANIFEST_FILE.open("r", encoding="utf-8") as file:
        manifest = json.load(file)

    articles = []

    for item in manifest:

        article_file = DATA_DIR / item["file"]

        if not article_file.exists():
            raise FileNotFoundError(
                f"Article not found: {article_file}"
            )

        content = article_file.read_text(encoding="utf-8")

        articles.append({
            "article_id": item["article_id"],
            "title": item["title"],
            "category": item["category"],
            "status": item["status"],
            "last_reviewed": item["last_reviewed"],
            "conflicts_with": item["conflicts_with"],
            "content": content,
        })

    return articles


# ==================================================
# 6. Prepare Articles for Search
# ==================================================

def prepare_articles(articles):

    prepared_articles = []

    for article in articles:

        # Ignore outdated articles
        if article["status"] != "current":
            continue

        searchable_text = (
            article["title"] + " " +
            article["category"] + " " +
            article["content"]
        )

        prepared_articles.append({
            **article,
            "searchable_text": normalize_text(searchable_text),
        })

    return prepared_articles


# ==================================================
# 6.5. Validate Article Conflicts
# ==================================================

def validate_article_conflicts(article, all_articles):

    conflicts = article.get("conflicts_with", [])

    if not conflicts:
        return True

    for conflict_id in conflicts:

        conflicting_article = next(
            (
                item for item in all_articles
                if item["article_id"] == conflict_id
            ),
            None
        )

        if conflicting_article is None:
            continue

        # Reject an article if it conflicts with a current article
        if conflicting_article["status"] == "current":
            return False

    return True

# ============================
# 7. Search Knowledge Base
# ============================

def search_knowledge(query, top_k=3):

    all_articles = load_knowledge_base()

    articles = prepare_articles(all_articles)

    # Keep only articles that pass conflict validation
    articles = [
        article for article in articles
        if validate_article_conflicts(article, all_articles)
    ]

    if not articles:
        return []

    # Expand and normalize the user query
    expanded_query = expand_query(query)
    normalized_query = normalize_text(expanded_query)

    # Prepare documents
    documents = [
        article["searchable_text"]
        for article in articles
    ]

    # Create TF-IDF vectors
    vectorizer = TfidfVectorizer(
        ngram_range=(1, 2),
        sublinear_tf=True,
        stop_words="english"
    )

    document_vectors = vectorizer.fit_transform(documents)

    # Convert query into a vector
    query_vector = vectorizer.transform([normalized_query])

    # Calculate cosine similarity
    similarities = cosine_similarity(
        query_vector,
        document_vectors
    ).flatten()

    # Rank articles by similarity
    ranked_indices = similarities.argsort()[::-1]

    results = []

    for index in ranked_indices[:top_k]:

        score = float(similarities[index])

        if score < MIN_RELEVANCE_SCORE:
            continue

        article = articles[index]

        results.append({
            "article_id": article["article_id"],
            "title": article["title"],
            "category": article["category"],
            "status": article["status"],
            "score": round(score, 4),
            "content": article["content"],
            "conflicts_with": article["conflicts_with"],
        })

    return results


if __name__ == "__main__":

    articles = load_knowledge_base()

    old_article = next(
        article for article in articles
        if article["article_id"] == "KB-004"
    )

    result = validate_article_conflicts(
        old_article,
        articles
    )

    print("TEST: Old conflicting article")
    print("Article:", old_article["article_id"])
    print("Accepted:", result)

    assert result is False, (
        "Old conflicting article should be rejected."
    )

    print("PASS: Old conflicting article was rejected.")
