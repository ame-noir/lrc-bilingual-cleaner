"""Bilingual LRC cleaner.

Strip timestamps from Chinese translation lines in bilingual .lrc files,
leaving original-language lines, credit lines and metadata untouched.
"""

from .core import CleanResult, clean_line, clean_text, is_chinese_translation

__all__ = ["CleanResult", "clean_line", "clean_text", "is_chinese_translation"]
__version__ = "0.1.0"
