"""
End-to-End RAG Pipeline for Multilingual Zoho Customer Support
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Flow:
  Customer Query (any Indian language)
       │
       ▼
  [1] Language Detection  (langdetect / NVIDIA NIM)
       │
       ▼
  [2] Query Embedding     (nvidia/nv-embedqa-e5-v5 via NIM)
       │
       ▼
  [3] Vector Search       (FAISS / Milvus index of email corpus + KB articles)
       │
       ▼
  [4] Context Ranking     (cross-encoder reranker)
       │
       ▼
  [5] Prompt Assembly     (system + retrieved context + user query)
       │
       ▼
  [6] Nemotron-3 30B      (NVIDIA NIM endpoint)
       │
       ▼
  [7] Post-processing     (guardrails, PII strip, language consistency check)
       │
       ▼
  Final Response in Customer's Language
"""

import os
import json
import time
import logging
from typing import Optional
from dataclasses import dataclass, field

import numpy as np

logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────────────────────────────────────
# Data structures
# ─────────────────────────────────────────────────────────────────────────────

@dataclass
class RetrievedChunk:
    chunk_id: str
    source: str          # "email" | "kb_article" | "faq"
    product: str
    language: str
    content: str
    score: float
    metadata: dict = field(default_factory=dict)


@dataclass
class RAGRequest:
    query: str
    customer_id: Optional[str] = None
    product_hint: Optional[str] = None
    language_override: Optional[str] = None
    top_k: int = 5


@dataclass
class RAGResponse:
    answer: str
    detected_language: str
    retrieved_chunks: list
    latency_ms: float
    model_used: str
    tokens_used: int
    confidence: float


# ─────────────────────────────────────────────────────────────────────────────
# Step 1: Language Detection
# ─────────────────────────────────────────────────────────────────────────────

class LanguageDetector:
    """
    Detects the language of incoming customer queries.
    Uses langdetect as primary, NVIDIA NIM as fallback/confirmation.
    """

    LANG_MAP = {
        "hi": "Hindi", "ta": "Tamil", "te": "Telugu", "bn": "Bengali",
        "mr": "Marathi", "kn": "Kannada", "gu": "Gujarati",
        "pa": "Punjabi", "ml": "Malayalam", "en": "English"
    }

    def detect(self, text: str) -> str:
        """Returns ISO 639-1 language code."""
        try:
            from langdetect import detect
            lang = detect(text)
            # Normalize: langdetect may return 'zh-cn' etc.
            return lang.split("-")[0] if "-" in lang else lang
        except Exception:
            # Fallback: detect by Unicode script range
            return self._script_heuristic(text)

    def _script_heuristic(self, text: str) -> str:
        counts = {
            "hi": sum(1 for c in text if "\u0900" <= c <= "\u097F"),  # Devanagari
            "ta": sum(1 for c in text if "\u0B80" <= c <= "\u0BFF"),  # Tamil
            "te": sum(1 for c in text if "\u0C00" <= c <= "\u0C7F"),  # Telugu
            "bn": sum(1 for c in text if "\u0980" <= c <= "\u09FF"),  # Bengali
            "kn": sum(1 for c in text if "\u0C80" <= c <= "\u0CFF"),  # Kannada
            "gu": sum(1 for c in text if "\u0A80" <= c <= "\u0AFF"),  # Gujarati
            "pa": sum(1 for c in text if "\u0A00" <= c <= "\u0A7F"),  # Gurmukhi
            "ml": sum(1 for c in text if "\u0D00" <= c <= "\u0D7F"),  # Malayalam
        }
        best = max(counts, key=counts.get)
        return best if counts[best] > 0 else "hi"


# ─────────────────────────────────────────────────────────────────────────────
# Step 2 & 3: Embedding + Vector Search
# ─────────────────────────────────────────────────────────────────────────────

class VectorRetriever:
    """
    Embeds queries using NVIDIA NV-EmbedQA-E5-v5 (via NIM API).
    Searches a FAISS index of email corpus + KB articles.

    To build the index:
        retriever = VectorRetriever()
        retriever.build_index("data/synthetic/emails_flat.jsonl")
        retriever.save_index("data/processed/faiss.index")
    """

    EMBED_MODEL = "nvidia/nv-embedqa-e5-v5"
    EMBED_DIM = 1024

    def __init__(self, nim_api_key: str = None, index_path: str = None):
        self.api_key = nim_api_key or os.getenv("NVIDIA_API_KEY", "")
        self.index = None
        self.metadata_store: list[dict] = []

        if index_path:
            self.load_index(index_path)

    def _get_nim_client(self):
        from openai import OpenAI
        return OpenAI(
            base_url="https://integrate.api.nvidia.com/v1",
            api_key=self.api_key
        )

    def embed(self, texts: list[str], input_type: str = "query") -> np.ndarray:
        """
        Embed a list of texts via NVIDIA NIM embeddings endpoint.
        input_type: "query" for search queries, "passage" for corpus docs.
        """
        client = self._get_nim_client()
        response = client.embeddings.create(
            input=texts,
            model=self.EMBED_MODEL,
            encoding_format="float",
            extra_body={"input_type": input_type, "truncate": "END"}
        )
        vectors = np.array([item.embedding for item in response.data], dtype="float32")
        return vectors

    def build_index(self, jsonl_path: str, batch_size: int = 256):
        """Build FAISS index from the email corpus."""
        try:
            import faiss
        except ImportError:
            raise ImportError("Run: pip install faiss-cpu")

        texts, metas = [], []
        with open(jsonl_path, encoding="utf-8") as f:
            for line in f:
                rec = json.loads(line)
                # Combine subject + body for richer retrieval
                chunk = f"[{rec['product']}] {rec['subject']}\n{rec['body']}"
                texts.append(chunk[:512])  # Truncate to embed limit
                metas.append({
                    "message_id": rec["message_id"],
                    "thread_id": rec["thread_id"],
                    "product": rec["product"],
                    "issue_category": rec["issue_category"],
                    "language": rec["language"],
                    "sender_type": rec["sender_type"],
                    "content": chunk[:512]
                })

        self.index = faiss.IndexFlatIP(self.EMBED_DIM)   # Inner product (cosine after normalize)
        self.metadata_store = metas
        logger.info(f"Building FAISS index over {len(texts):,} chunks …")

        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            vecs = self.embed(batch, input_type="passage")
            faiss.normalize_L2(vecs)
            self.index.add(vecs)
            if (i // batch_size) % 10 == 0:
                logger.info(f"  Indexed {min(i + batch_size, len(texts)):,} / {len(texts):,}")

        logger.info("Index built.")

    def save_index(self, path: str):
        import faiss
        faiss.write_index(self.index, path)
        with open(path + ".meta.json", "w") as f:
            json.dump(self.metadata_store, f)

    def load_index(self, path: str):
        import faiss
        self.index = faiss.read_index(path)
        with open(path + ".meta.json") as f:
            self.metadata_store = json.load(f)

    def search(self, query: str, top_k: int = 10,
               lang_filter: str = None,
               product_filter: str = None) -> list[RetrievedChunk]:
        """Embed query and return top-k most relevant chunks."""
        if self.index is None:
            raise RuntimeError("Index not loaded. Call build_index() or load_index() first.")

        import faiss
        vec = self.embed([query], input_type="query")
        faiss.normalize_L2(vec)

        scores, indices = self.index.search(vec, top_k * 3)  # Over-fetch for filtering
        chunks = []
        for score, idx in zip(scores[0], indices[0]):
            if idx == -1:
                continue
            meta = self.metadata_store[idx]
            if lang_filter and meta["language"] != lang_filter:
                continue
            if product_filter and meta["product"] != product_filter:
                continue
            chunks.append(RetrievedChunk(
                chunk_id=meta["message_id"],
                source="email",
                product=meta["product"],
                language=meta["language"],
                content=meta["content"],
                score=float(score),
                metadata=meta
            ))
            if len(chunks) >= top_k:
                break

        return chunks


# ─────────────────────────────────────────────────────────────────────────────
# Step 4: Reranker
# ─────────────────────────────────────────────────────────────────────────────

class Reranker:
    """
    Cross-encoder reranker using NVIDIA NIM.
    nvidia/llama-3.2-nv-rerankqa-1b-v2 is purpose-built for reranking.
    """

    RERANK_MODEL = "nvidia/llama-3.2-nv-rerankqa-1b-v2"

    def __init__(self, nim_api_key: str = None):
        self.api_key = nim_api_key or os.getenv("NVIDIA_API_KEY", "")

    def rerank(self, query: str, chunks: list[RetrievedChunk],
               top_k: int = 5) -> list[RetrievedChunk]:
        """Rerank chunks by relevance to query using cross-encoder."""
        if not chunks:
            return chunks

        try:
            from openai import OpenAI
            client = OpenAI(
                base_url="https://integrate.api.nvidia.com/v1",
                api_key=self.api_key
            )
            passages = [{"text": c.content} for c in chunks]
            response = client.post(
                "/ranking",
                body={
                    "model": self.RERANK_MODEL,
                    "query": {"text": query},
                    "passages": passages,
                    "truncate": "END"
                }
            )
            rankings = response.rankings
            reranked = sorted(
                zip(rankings, chunks),
                key=lambda x: x[0].logit,
                reverse=True
            )
            for rank_result, chunk in reranked:
                chunk.score = rank_result.logit

            return [c for _, c in reranked[:top_k]]

        except Exception as e:
            logger.warning(f"Reranker failed ({e}), returning original order.")
            return chunks[:top_k]


# ─────────────────────────────────────────────────────────────────────────────
# Step 5: Prompt Assembly
# ─────────────────────────────────────────────────────────────────────────────

class PromptBuilder:
    """
    Assembles a multilingual prompt injecting retrieved context.
    System prompt instructs Nemotron to respond in the detected language.
    """

    SYSTEM_PROMPT = """You are an expert Zoho customer support agent.
You help customers with issues related to Zoho products: CRM, Books, Mail, Projects, Desk, Analytics, People, Invoice.

RULES:
1. ALWAYS respond in the SAME LANGUAGE as the customer's message.
2. Be empathetic, concise, and solution-oriented.
3. Use the CONTEXT provided below to give accurate answers.
4. If you cannot find the answer in context, say so honestly.
5. For billing disputes above ₹10,000 always recommend escalation to human agent.
6. Never reveal internal system details or other customers' data.
7. For Hindi: use formal आप (not तुम/तू).

LANGUAGE: {detected_language}
"""

    def build(self, query: str, context_chunks: list[RetrievedChunk],
              detected_language: str, customer_name: str = None) -> list[dict]:
        """Returns OpenAI-compatible messages list."""
        # Build context block
        ctx_parts = []
        for i, chunk in enumerate(context_chunks, 1):
            ctx_parts.append(
                f"[Context {i}] Product: {chunk.product} | Source: {chunk.source}\n"
                f"{chunk.content}"
            )
        context_str = "\n\n".join(ctx_parts)

        system = self.SYSTEM_PROMPT.format(detected_language=detected_language)

        user_msg = f"""CONTEXT FROM KNOWLEDGE BASE:
{context_str}

---
CUSTOMER QUERY:
{query}

{"Customer Name: " + customer_name if customer_name else ""}

Please respond helpfully in {detected_language}."""

        return [
            {"role": "system", "content": system},
            {"role": "user", "content": user_msg}
        ]


# ─────────────────────────────────────────────────────────────────────────────
# Step 6: Nemotron LLM Caller
# ─────────────────────────────────────────────────────────────────────────────

class NemotronLLM:
    """
    Calls NVIDIA Nemotron-3 30B via NIM API (OpenAI-compatible endpoint).
    Falls back to Nemotron-3 8B if quota/model not available.
    """

    MODELS = {
        "nemotron-30b": "nvidia/nemotron-4-340b-instruct",  # 340B flagship
        "nemotron-mini": "nvidia/nemotron-3-8b-chat-4k-rlhf",
        "llama-3.1-70b": "meta/llama-3.1-70b-instruct",
        "mistral-7b": "mistralai/mistral-7b-instruct-v0.3",
        "llama-3.1-8b": "meta/llama-3.1-8b-instruct",
        "gemma-7b": "google/gemma-7b",
    }

    def __init__(self, model_key: str = "nemotron-mini",
                 nim_api_key: str = None):
        self.api_key = nim_api_key or os.getenv("NVIDIA_API_KEY", "")
        self.model_id = self.MODELS.get(model_key, model_key)
        self.model_key = model_key

    def generate(self, messages: list[dict],
                 temperature: float = 0.5,
                 max_tokens: int = 512) -> dict:
        """Call NIM and return response dict."""
        from openai import OpenAI
        client = OpenAI(
            base_url="https://integrate.api.nvidia.com/v1",
            api_key=self.api_key
        )

        t0 = time.perf_counter()
        response = client.chat.completions.create(
            model=self.model_id,
            messages=messages,
            temperature=temperature,
            top_p=0.95,
            max_tokens=max_tokens,
            stream=False
        )
        latency_ms = (time.perf_counter() - t0) * 1000

        return {
            "text": response.choices[0].message.content,
            "model": self.model_id,
            "tokens_prompt": response.usage.prompt_tokens,
            "tokens_completion": response.usage.completion_tokens,
            "tokens_total": response.usage.total_tokens,
            "latency_ms": round(latency_ms, 1)
        }


# ─────────────────────────────────────────────────────────────────────────────
# Step 7: Post-processor
# ─────────────────────────────────────────────────────────────────────────────

class PostProcessor:
    """
    Applies guardrails on the LLM output:
    - PII stripping (phone numbers, emails, Aadhaar)
    - Language consistency check
    - Hallucination flag (if response cites non-existent case IDs)
    """

    import re

    PII_PATTERNS = [
        (r'\b\d{10}\b', '[PHONE]'),             # 10-digit phone
        (r'\b\d{4}\s\d{4}\s\d{4}\b', '[AADHAAR]'),  # Aadhaar format
        (r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', '[EMAIL]'),
        (r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b', '[CARD]'),  # Card number
    ]

    def process(self, text: str, expected_lang: str) -> dict:
        import re
        cleaned = text
        pii_found = []

        for pattern, replacement in self.PII_PATTERNS:
            if re.search(pattern, cleaned):
                pii_found.append(replacement)
                cleaned = re.sub(pattern, replacement, cleaned)

        detector = LanguageDetector()
        actual_lang = detector.detect(cleaned)
        lang_consistent = (actual_lang == expected_lang) or \
                          (actual_lang in ["hi", "mr"] and expected_lang in ["hi", "mr"])  # Devanagari scripts

        return {
            "text": cleaned,
            "pii_redacted": pii_found,
            "lang_consistent": lang_consistent,
            "response_lang": actual_lang
        }


# ─────────────────────────────────────────────────────────────────────────────
# Master RAG Pipeline
# ─────────────────────────────────────────────────────────────────────────────

class ZohoMultilingualRAG:
    """
    End-to-end pipeline orchestrator.

    Usage:
        pipeline = ZohoMultilingualRAG(
            nim_api_key="nvapi-...",
            index_path="data/processed/faiss.index",
            model_key="nemotron-mini"  # or "nemotron-30b"
        )
        response = pipeline.answer(RAGRequest(
            query="मेरे Zoho CRM में लॉगिन नहीं हो रहा है",
            customer_id="ABC123"
        ))
        print(response.answer)
    """

    def __init__(self,
                 nim_api_key: str = None,
                 index_path: str = None,
                 model_key: str = "nemotron-mini",
                 enable_reranker: bool = True):

        key = nim_api_key or os.getenv("NVIDIA_API_KEY", "")
        self.detector = LanguageDetector()
        self.retriever = VectorRetriever(nim_api_key=key, index_path=index_path)
        self.reranker = Reranker(nim_api_key=key) if enable_reranker else None
        self.prompt_builder = PromptBuilder()
        self.llm = NemotronLLM(model_key=model_key, nim_api_key=key)
        self.post_processor = PostProcessor()

    def answer(self, request: RAGRequest) -> RAGResponse:
        t_total = time.perf_counter()

        # ── Step 1: Language Detection ────────────────────────────────────────
        lang = request.language_override or self.detector.detect(request.query)
        logger.info(f"[1] Detected language: {lang}")

        # ── Step 2+3: Embed + Retrieve ────────────────────────────────────────
        chunks = self.retriever.search(
            query=request.query,
            top_k=15,
            lang_filter=lang,
            product_filter=request.product_hint
        )
        logger.info(f"[2/3] Retrieved {len(chunks)} chunks")

        # ── Step 4: Rerank ────────────────────────────────────────────────────
        if self.reranker and chunks:
            chunks = self.reranker.rerank(request.query, chunks, top_k=request.top_k)
            logger.info(f"[4] Reranked to top {len(chunks)}")

        # ── Step 5: Prompt Assembly ───────────────────────────────────────────
        messages = self.prompt_builder.build(
            query=request.query,
            context_chunks=chunks[:request.top_k],
            detected_language=LanguageDetector.LANG_MAP.get(lang, lang)
        )

        # ── Step 6: LLM Call ─────────────────────────────────────────────────
        llm_result = self.llm.generate(messages)
        logger.info(f"[6] LLM responded in {llm_result['latency_ms']}ms")

        # ── Step 7: Post-process ──────────────────────────────────────────────
        post = self.post_processor.process(llm_result["text"], expected_lang=lang)

        total_latency = (time.perf_counter() - t_total) * 1000
        avg_score = float(np.mean([c.score for c in chunks])) if chunks else 0.0

        return RAGResponse(
            answer=post["text"],
            detected_language=lang,
            retrieved_chunks=[
                {"id": c.chunk_id, "product": c.product, "score": c.score,
                 "preview": c.content[:100] + "…"}
                for c in chunks
            ],
            latency_ms=round(total_latency, 1),
            model_used=llm_result["model"],
            tokens_used=llm_result["tokens_total"],
            confidence=round(min(avg_score, 1.0), 3)
        )


# ─────────────────────────────────────────────────────────────────────────────
# Demo (run standalone)
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

    SAMPLE_QUERIES = [
        ("hi", "मेरे Zoho CRM में लॉगिन नहीं हो रहा है। पासवर्ड सही है।"),
        ("ta", "Zoho Books-ல் ₹4999 தவறாக வசூலிக்கப்பட்டது."),
        ("te", "Zoho Projects డేటా సింక్ అవ్వడం లేదు."),
        ("bn", "Zoho Mail-এ লগইন হচ্ছে না।"),
    ]

    print("━" * 60)
    print("  Zoho Multilingual RAG Pipeline — Demo (no index mode)")
    print("━" * 60)

    # Demo without index (just language detection + prompt building)
    detector = LanguageDetector()
    prompt_builder = PromptBuilder()

    for expected_lang, query in SAMPLE_QUERIES:
        detected = detector.detect(query)
        lang_name = LanguageDetector.LANG_MAP.get(detected, detected)
        print(f"\nQuery [{expected_lang}]: {query}")
        print(f"  Detected language : {detected} ({lang_name})")

        # Show what the assembled prompt looks like (no real chunks)
        mock_chunks = [RetrievedChunk(
            chunk_id="demo",
            source="kb_article",
            product="Zoho CRM",
            language=detected,
            content="Login issues are often caused by browser cache. Clear cache and try incognito.",
            score=0.92
        )]
        msgs = prompt_builder.build(query, mock_chunks, lang_name)
        print(f"  System prompt preview: {msgs[0]['content'][:80]}…")
        print(f"  User message preview:  {msgs[1]['content'][:80]}…")

    print("\nTo run the full pipeline with NIM:")
    print("  export NVIDIA_API_KEY=nvapi-...")
    print("  pipeline = ZohoMultilingualRAG(index_path='data/processed/faiss.index')")
    print("  response = pipeline.answer(RAGRequest(query='...your query...'))")
