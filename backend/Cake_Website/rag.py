"""
Lightweight grounded RAG (Retrieval-Augmented Generation) engine for Crumb Room Bakehouse.
Indexes live database Cake & Category records alongside bakery policy/FAQ documents,
retrieves the top-k relevant chunks with TF-IDF cosine similarity, and builds a cited answer.
"""
from collections import Counter
import hashlib
import math
import re

from django.core.cache import cache
from Cake_Website.models import Cake

STOPWORDS = {
    'the', 'a', 'an', 'is', 'are', 'of', 'to', 'for', 'in', 'on', 'and', 'or', 'with',
    'what', 'which', 'how', 'do', 'you', 'have', 'any', 'can', 'i', 'me', 'my', 'it',
    'this', 'that', 'about', 'at', 'from', 'by', 'be', 'as', 'your', 'our', 'we',
}

POLICY_DOCS = [
    {
        'id': 'policy-hours',
        'title': 'Opening Hours & Pickup',
        'type': 'policy',
        'text': 'Crumb Room is open Tuesday to Sunday from 09:00 to 19:00 at Housing Board Colony, Pithampur, Near Sharma Jalebi Shop. Bakery pickup is free and orders are held chilled until closing.',
    },
    {
        'id': 'policy-delivery',
        'title': 'Local Delivery & Fees',
        'type': 'policy',
        'text': 'Local courier delivery costs €6.50 flat within the city zone. Orders placed before 14:00 can be scheduled for next-day delivery.',
    },
    {
        'id': 'policy-coupons',
        'title': 'Active Coupon Codes',
        'type': 'policy',
        'text': 'Use code FRESH10 for 10% off orders over €25, WEEKEND5 for €5 off orders over €30, or BAKEHOUSE15 for 15% off orders over €60.',
    },
    {
        'id': 'policy-custom',
        'title': 'Custom Cake Lead Time',
        'type': 'policy',
        'text': 'Custom celebration and wedding cakes require at least 48 hours notice. We offer classic, eggless, vegan, and gluten-free recipes with tasting boxes on Fridays.',
    },
    {
        'id': 'policy-dietary',
        'title': 'Dietary & Allergen Policy',
        'type': 'policy',
        'text': 'We bake eggless (Pistachio Rose Layer), vegan (Vegan Tahini Cocoa), and gluten-free (Burnt Basque Honey) options. All cakes are made in a shared kitchen handling wheat, dairy, eggs, sesame, and tree nuts.',
    },
    {
        'id': 'policy-bowlroom',
        'title': 'Bowl Room Interactive Tour',
        'type': 'policy',
        'text': 'The repository also includes the standalone Bowl Room interactive WebGL walkthrough of the indoor skate shop at /bowl-room/ with five live switches and six video walk clips.',
    },
]


def _tokenize(text: str):
    tokens = re.findall(r'[a-z0-9]+', (text or '').lower())
    return [t for t in tokens if len(t) > 1 and t not in STOPWORDS]


def _build_corpus():
    docs = list(POLICY_DOCS)
    for cake in Cake.objects.filter(is_available=True).select_related('category'):
        docs.append({
            'id': f'cake-{cake.slug}',
            'title': cake.name,
            'type': 'cake',
            'slug': cake.slug,
            'price': float(cake.price),
            'dietary': cake.get_dietary_display(),
            'text': (
                f'{cake.name}. {cake.subtitle}. Category: {cake.category.name}. '
                f'Flavor: {cake.flavor}. Size: {cake.size_label}. Price: €{cake.price}. '
                f'Dietary: {cake.get_dietary_display()}. Allergens: {cake.allergens}. '
                f'Stock: {cake.stock}. {cake.description}'
            ),
        })
    return docs


def retrieve(query: str, top_k: int = 4):
    docs = _build_corpus()
    q_tokens = _tokenize(query)
    if not q_tokens:
        return docs[:top_k]

    doc_tokens = [_tokenize(d['title'] + ' ' + d['text']) for d in docs]
    n_docs = len(docs)
    df = Counter()
    for toks in doc_tokens:
        for t in set(toks):
            df[t] += 1

    idf = {t: math.log((n_docs + 1) / (df[t] + 1)) + 1.0 for t in df}

    def vec(toks):
        tf = Counter(toks)
        return {t: (c / len(toks)) * idf.get(t, 1.0) for t, c in tf.items()} if toks else {}

    q_vec = vec(q_tokens)
    q_norm = math.sqrt(sum(v * v for v in q_vec.values())) or 1.0

    scored = []
    for doc, toks in zip(docs, doc_tokens):
        d_vec = vec(toks)
        d_norm = math.sqrt(sum(v * v for v in d_vec.values())) or 1.0
        dot = sum(v * d_vec.get(k, 0.0) for k, v in q_vec.items())
        score = dot / (q_norm * d_norm)
        # Boost exact substring match in title
        if any(t in doc['title'].lower() for t in q_tokens):
            score += 0.18
        scored.append((round(score, 4), doc))

    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [{'score': s, **d} for s, d in scored[:top_k] if s > 0]


def answer_query(query: str, top_k: int = 4):
    clean_q = (query or '').strip()
    digest = hashlib.sha256(clean_q.lower().encode('utf-8')).hexdigest()[:24]
    cache_key = f'rag:q:{digest}'
    cached = cache.get(cache_key)
    if cached:
        return {**cached, 'cached': True}

    sources = retrieve(clean_q, top_k=top_k)
    if not sources:
        result = {
            'query': clean_q,
            'answer': (
                'I could not find a direct match in the bakery catalog or policy docs. '
                'Try asking about flavors (chocolate, pistachio, Basque), dietary options '
                '(vegan, eggless, gluten-free), delivery fees, coupon codes, or custom cakes.'
            ),
            'sources': [],
            'engine': 'local-tfidf-rag',
            'cached': False,
        }
        return result

    lines = []
    for src in sources[:3]:
        if src['type'] == 'cake':
            lines.append(
                f"{src['title']} (€{src['price']:.2f}, {src['dietary']}) — "
                f"{src['text'].split('. ')[1]}."
            )
        else:
            lines.append(src['text'])

    result = {
        'query': clean_q,
        'answer': ' '.join(lines),
        'sources': [
            {
                'id': s['id'],
                'title': s['title'],
                'type': s['type'],
                'score': s['score'],
                'slug': s.get('slug'),
                'price': s.get('price'),
            }
            for s in sources
        ],
        'engine': 'local-tfidf-rag',
        'cached': False,
    }
    cache.set(cache_key, result, timeout=180)
    return result
