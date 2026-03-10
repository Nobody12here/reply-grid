"""
Text chunking utilities for splitting documents into manageable pieces.
"""

import re
from typing import Any, List

import numpy as np

try:
    from sentence_transformers import SentenceTransformer
except ImportError:  # pragma: no cover - optional in some environments
    SentenceTransformer = None


class TextChunker:
    """
    Splits text into overlapping chunks for embedding.
    """
    
    def __init__(
        self,
        chunk_size: int = 500,
        chunk_overlap: int = 50,
        embedding_model: Any = None,
        model_name: str = "all-MiniLM-L6-v2"
    ):
        """
        Initialize text chunker.
        
        Args:
            chunk_size: Maximum characters per chunk
            chunk_overlap: Overlap between consecutive chunks
            embedding_model: Pre-loaded SentenceTransformer-compatible model
            model_name: Model to load when embedding_model is not provided
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.embedding_model = embedding_model
        self.model_name = model_name

    def _get_embedding_model(self) -> Any:
        """
        Lazily load embedding model for semantic chunking.
        """
        if self.embedding_model is not None:
            return self.embedding_model

        if SentenceTransformer is None:
            return None

        self.embedding_model = SentenceTransformer(self.model_name)
        return self.embedding_model
    
    def chunk_text(self, text: str) -> List[str]:
        """
        Split text into overlapping chunks.
        
        Args:
            text: Text to chunk
            
        Returns:
            List of text chunks
        """
        if not text:
            return []

        if len(text) <= self.chunk_size:
            return [text] if text else []
        
        # Split into sentences
        sentences = self._split_into_sentences(text)

        if len(sentences) <= 1:
            return self._split_oversized_sentences(sentences)

        semantic_groups = self._build_semantic_groups(sentences)
        return self._pack_groups_into_chunks(semantic_groups)

    def _build_semantic_groups(self, sentences: List[str]) -> List[List[str]]:
        """
        Group adjacent sentences by semantic similarity.
        """
        model = self._get_embedding_model()

        # Fall back to simple sentence groups when no embedding model is available.
        if model is None or len(sentences) <= 2:
            return [[sentence] for sentence in sentences]

        embeddings = model.encode(
            sentences,
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False
        )

        adjacent_similarity = np.sum(embeddings[:-1] * embeddings[1:], axis=1)
        threshold = self._similarity_threshold(adjacent_similarity)

        groups: List[List[str]] = []
        current_group = [sentences[0]]

        for idx, similarity in enumerate(adjacent_similarity):
            if similarity < threshold:
                groups.append(current_group)
                current_group = [sentences[idx + 1]]
            else:
                current_group.append(sentences[idx + 1])

        if current_group:
            groups.append(current_group)

        return groups

    def _similarity_threshold(self, similarities: np.ndarray) -> float:
        """
        Compute adaptive boundary threshold for topic shifts.
        """
        if similarities.size == 0:
            return 0.3

        percentile_cutoff = float(np.percentile(similarities, 30))
        mean = float(np.mean(similarities))
        std = float(np.std(similarities))
        robust_cutoff = mean - (0.5 * std)

        # Keep threshold in a sane range across different document styles.
        return float(np.clip(min(percentile_cutoff, robust_cutoff), 0.15, 0.75))

    def _pack_groups_into_chunks(self, groups: List[List[str]]) -> List[str]:
        """
        Pack semantic groups into size-bounded chunks with overlap.
        """
        chunks: List[str] = []
        current_sentences: List[str] = []
        current_length = 0

        for group in groups:
            group_text = ' '.join(group)

            # Oversized group: flush current chunk and split this group by sentence length.
            if len(group_text) > self.chunk_size:
                if current_sentences:
                    chunks.append(' '.join(current_sentences))
                    current_sentences = []
                    current_length = 0

                for split_chunk in self._split_oversized_sentences(group):
                    chunks.append(split_chunk)
                continue

            projected_length = current_length + len(group_text) + (1 if current_sentences else 0)

            if projected_length > self.chunk_size and current_sentences:
                chunks.append(' '.join(current_sentences))

                overlap_sentences = self._get_overlap_sentences(current_sentences)
                current_sentences = overlap_sentences + group
                current_length = len(' '.join(current_sentences))
            else:
                current_sentences.extend(group)
                current_length = len(' '.join(current_sentences))

        if current_sentences:
            chunks.append(' '.join(current_sentences))

        return chunks

    def _split_oversized_sentences(self, sentences: List[str]) -> List[str]:
        """
        Split oversized sentence sequences to satisfy chunk size constraints.
        """
        chunks: List[str] = []
        current: List[str] = []

        for sentence in sentences:
            if len(sentence) > self.chunk_size:
                if current:
                    chunks.append(' '.join(current))
                    current = []
                chunks.extend(self._split_long_sentence(sentence))
                continue

            candidate = ' '.join(current + [sentence]) if current else sentence
            if len(candidate) > self.chunk_size:
                chunks.append(' '.join(current))
                current = [sentence]
            else:
                current.append(sentence)

        if current:
            chunks.append(' '.join(current))

        return chunks

    def _split_long_sentence(self, sentence: str) -> List[str]:
        """
        Split a single very long sentence by words as a last resort.
        """
        words = sentence.split()
        if not words:
            return []

        parts: List[str] = []
        current_words: List[str] = []

        for word in words:
            candidate = ' '.join(current_words + [word]) if current_words else word
            if len(candidate) > self.chunk_size and current_words:
                parts.append(' '.join(current_words))
                current_words = [word]
            else:
                current_words.append(word)

        if current_words:
            parts.append(' '.join(current_words))

        return parts
        
    def _split_into_sentences(self, text: str) -> List[str]:
        """
        Split text into sentences.
        
        Args:
            text: Text to split
            
        Returns:
            List of sentences
        """
        # Preserve paragraph boundaries before sentence splitting for better coherence.
        paragraphs = [p.strip() for p in text.split('\n') if p.strip()]
        sentences: List[str] = []

        for paragraph in paragraphs:
            paragraph_sentences = re.split(r'(?<=[.!?])\s+', paragraph)
            sentences.extend([s.strip() for s in paragraph_sentences if s.strip()])

        return [s.strip() for s in sentences if s.strip()]

    def _get_overlap_sentences(self, sentences: List[str]) -> List[str]:
        """
        Get overlap sentence list from end of current chunk.
        
        Args:
            sentences: List of sentences in current chunk
            
        Returns:
            Overlap sentences
        """
        if not sentences:
            return []

        overlap: List[str] = []
        running_length = 0

        for sentence in reversed(sentences):
            sentence_len = len(sentence)
            if overlap and running_length + sentence_len > self.chunk_overlap:
                break
            overlap.insert(0, sentence)
            running_length += sentence_len + 1

        return overlap


def chunk_document(
    text: str,
    chunk_size: int = 500,
    chunk_overlap: int = 50,
    embedding_model: Any = None,
    model_name: str = "all-MiniLM-L6-v2"
) -> List[str]:
    """
    Convenience function to chunk a document.
    
    Args:
        text: Text to chunk
        chunk_size: Maximum characters per chunk
        chunk_overlap: Overlap between chunks
        embedding_model: Pre-loaded SentenceTransformer-compatible model
        model_name: Model to load when embedding_model is not provided
        
    Returns:
        List of text chunks
    """
    chunker = TextChunker(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        embedding_model=embedding_model,
        model_name=model_name
    )
    return chunker.chunk_text(text)
