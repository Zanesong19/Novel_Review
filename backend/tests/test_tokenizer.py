"""
Tests for Chinese tokenization functionality.
"""
import pytest
from app.utils.tokenizer import (
    tokenize_chinese,
    tokenize_query,
    build_fts_query,
    is_chinese_text,
    extract_keywords,
)


class TestTokenizer:
    """Tests for Chinese tokenization."""
    
    def test_is_chinese_text(self):
        """Test Chinese text detection."""
        assert is_chinese_text("崇祯皇帝") == True
        assert is_chinese_text("大明档案") == True
        assert is_chinese_text("Hello World") == False
        assert is_chinese_text("Hello 世界") == True
        assert is_chinese_text("") == False
    
    def test_tokenize_chinese(self):
        """Test Chinese text tokenization."""
        text = "崇祯皇帝是大明王朝最后一位皇帝"
        result = tokenize_chinese(text)
        
        # Result should be space-separated tokens
        assert isinstance(result, str)
        tokens = result.split()
        assert len(tokens) > 0
        
        # Should contain key terms
        assert "崇祯" in result or "皇帝" in result or "大明" in result
    
    def test_tokenize_chinese_mixed(self):
        """Test tokenization of mixed Chinese-English text."""
        text = "React 是一个前端框架"
        result = tokenize_chinese(text)
        
        assert "React" in result
        assert "前端" in result or "框架" in result
    
    def test_tokenize_query_chinese(self):
        """Test query tokenization for Chinese."""
        query = "崇祯皇帝"
        tokens = tokenize_query(query)
        
        assert isinstance(tokens, list)
        assert len(tokens) > 0
        # Should contain partial terms from jieba
        assert any("崇" in t or "祯" in t or "皇帝" in t for t in tokens)
    
    def test_tokenize_query_english(self):
        """Test query tokenization for English."""
        query = "React component"
        tokens = tokenize_query(query)
        
        assert tokens == ["React", "component"]
    
    def test_build_fts_query_chinese(self):
        """Test FTS5 query building for Chinese."""
        query = "大明档案"
        fts_query = build_fts_query(query)
        
        # Should be OR-quoted query
        assert "OR" in fts_query
        assert '"' in fts_query
    
    def test_build_fts_query_english(self):
        """Test FTS5 query building for English."""
        query = "React component"
        fts_query = build_fts_query(query)
        
        # Should be OR-quoted query
        assert "OR" in fts_query
        assert '"React"' in fts_query
        assert '"component"' in fts_query
    
    def test_tokenize_empty(self):
        """Test tokenization of empty string."""
        assert tokenize_chinese("") == ""
        assert tokenize_query("") == []
        assert build_fts_query("") == ""
    
    def test_extract_keywords(self):
        """Test keyword extraction."""
        text = "崇祯皇帝是大明王朝最后一位皇帝，他在煤山自缢身亡。"
        keywords = extract_keywords(text, top_n=5)
        
        assert isinstance(keywords, list)
        assert len(keywords) <= 5
        # Should contain relevant keywords
        assert len(keywords) > 0