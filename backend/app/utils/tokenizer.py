"""
Chinese text tokenization utilities using jieba.

This module provides tokenization functions for Chinese text to improve
FTS5 full-text search capabilities.
"""
import re
import jieba
from typing import List, Set

# Optional: Add custom dictionary entries for domain-specific terms
# jieba.add_word("大明档案")
# jieba.add_word("崇祯皇帝")


def tokenize_chinese(text: str) -> str:
    """
    Tokenize Chinese text using jieba.
    
    Args:
        text: Input text (may contain Chinese and English)
    
    Returns:
        Space-separated tokens suitable for FTS5 indexing
    """
    if not text:
        return ""
    
    # Use jieba for segmentation
    # cut_for_search mode provides better granularity for search
    words = jieba.cut_for_search(text)
    
    # Join with spaces for FTS5
    tokens = []
    for word in words:
        word = word.strip()
        if word:
            tokens.append(word)
    
    return ' '.join(tokens)


def tokenize_query(query: str) -> List[str]:
    """
    Tokenize a search query for FTS5 MATCH.
    
    Args:
        query: User's search query
    
    Returns:
        List of tokens for FTS5 query
    """
    if not query:
        return []
    
    # Check if query contains Chinese characters
    has_chinese = bool(re.search(r'[\u4e00-\u9fff]', query))
    
    if has_chinese:
        # Use jieba for Chinese text
        words = jieba.cut_for_search(query)
        tokens = [w.strip() for w in words if w.strip()]
    else:
        # For English, just split by whitespace
        tokens = query.split()
    
    return tokens


def build_fts_query(query: str) -> str:
    """
    Build an FTS5 MATCH query from user input.
    
    Uses OR logic for tokens to match any of them.
    For Chinese, also adds the original query as a phrase.
    
    Args:
        query: User's search query
    
    Returns:
        FTS5 MATCH compatible query string
    """
    if not query:
        return ""
    
    tokens = tokenize_query(query)
    if not tokens:
        return ""
    
    # Build OR query
    # Each token is quoted to handle special characters
    quoted_tokens = [f'"{t}"' for t in tokens]
    
    # Use OR to match any token
    fts_query = ' OR '.join(quoted_tokens)
    
    return fts_query


def is_chinese_text(text: str) -> bool:
    """
    Check if text contains Chinese characters.
    
    Args:
        text: Input text
    
    Returns:
        True if text contains Chinese characters
    """
    return bool(re.search(r'[\u4e00-\u9fff]', text))


def extract_keywords(text: str, top_n: int = 10) -> List[str]:
    """
    Extract top keywords from text using TF-IDF.
    
    Args:
        text: Input text
        top_n: Number of keywords to extract
    
    Returns:
        List of top keywords
    """
    import jieba.analyse
    
    keywords = jieba.analyse.extract_tags(text, topK=top_n)
    return keywords