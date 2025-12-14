#!/usr/bin/env python3
"""
测试提示词库转换工具的所有方法
"""
import pytest
from pathlib import Path
import sys
import json

sys.path.insert(0, str(Path(__file__).parent.parent / "libs" / "external" / "prompts-library"))

from main import (
    get_repo_root,
    list_excel_files,
    has_prompt_files,
    list_doc_sets,
    build_candidates,
    Candidate
)

from scripts.convert_local import ExcelPromptConverter
from scripts.docs_to_excel import extract_rc, list_sheet_folders


class TestMainFunctions:
    """测试main.py中的函数"""

    def test_get_repo_root(self):
        """测试获取仓库根目录"""
        root = get_repo_root()
        assert root.is_dir()
        assert root.name == "prompts-library" or "prompts_library" in str(root)

    def test_list_excel_files(self, tmp_path):
        """测试列出Excel文件"""
        excel_dir = tmp_path / "excel"
        excel_dir.mkdir()
        
        # 创建测试Excel文件
        (excel_dir / "test1.xlsx").touch()
        (excel_dir / "test2.xlsx").touch()
        (excel_dir / "not_excel.txt").touch()
        
        files = list_excel_files(excel_dir)
        
        assert len(files) == 2
        assert all(f.suffix == ".xlsx" for f in files)

    def test_list_excel_files_empty_directory(self, tmp_path):
        """测试空目录"""
        excel_dir = tmp_path / "empty"
        excel_dir.mkdir()
        
        files = list_excel_files(excel_dir)
        
        assert len(files) == 0

    def test_list_excel_files_nonexistent_directory(self, tmp_path):
        """测试不存在的目录"""
        excel_dir = tmp_path / "nonexistent"
        
        files = list_excel_files(excel_dir)
        
        assert len(files) == 0

    def test_has_prompt_files_true(self, tmp_path):
        """测试检测到提示词文件"""
        # 创建符合格式的提示词文件
        prompt_file = tmp_path / "(1,1)_test_prompt.md"
        prompt_file.write_text("Test prompt content")
        
        assert has_prompt_files(tmp_path) is True

    def test_has_prompt_files_false(self, tmp_path):
        """测试没有提示词文件"""
        # 创建不符合格式的文件
        (tmp_path / "regular_file.md").touch()
        
        assert has_prompt_files(tmp_path) is False

    def test_has_prompt_files_in_subdirectory(self, tmp_path):
        """测试子目录中的提示词文件"""
        subdir = tmp_path / "subdir"
        subdir.mkdir()
        
        prompt_file = subdir / "(2,3)_prompt.md"
        prompt_file.write_text("Content")
        
        assert has_prompt_files(tmp_path) is True

    def test_list_doc_sets(self, tmp_path):
        """测试列出文档集"""
        docs_dir = tmp_path / "docs"
        docs_dir.mkdir()
        
        # 创建包含提示词文件的子目录
        set1 = docs_dir / "set1"
        set1.mkdir()
        (set1 / "(1,1)_prompt.md").write_text("Content")
        
        set2 = docs_dir / "set2"
        set2.mkdir()
        (set2 / "(2,2)_prompt.md").write_text("Content")
        
        # 创建不包含提示词文件的子目录
        empty_set = docs_dir / "empty"
        empty_set.mkdir()
        
        doc_sets = list_doc_sets(docs_dir)
        
        # list_doc_sets可能包含父目录本身(如果包含提示词文件)和子目录
        # 在这个测试中，docs_dir本身不包含提示词文件，只有子目录包含
        assert len(doc_sets) >= 2
        assert set1 in doc_sets
        assert set2 in doc_sets
        assert empty_set not in doc_sets

    def test_build_candidates(self, tmp_path):
        """测试构建候选列表"""
        # 创建Excel文件
        excel_dir = tmp_path / "excel"
        excel_dir.mkdir()
        (excel_dir / "test.xlsx").touch()
        
        # 创建文档集
        docs_dir = tmp_path / "docs"
        docs_dir.mkdir()
        set_dir = docs_dir / "set1"
        set_dir.mkdir()
        (set_dir / "(1,1)_prompt.md").write_text("Content")
        
        candidates = build_candidates(tmp_path, excel_dir, docs_dir)
        
        # 至少有1个Excel候选和1个docs候选
        assert len(candidates) >= 2
        excel_candidates = [c for c in candidates if c.kind == "excel"]
        docs_candidates = [c for c in candidates if c.kind == "docs"]
        assert len(excel_candidates) == 1
        assert len(docs_candidates) >= 1


class TestExcelPromptConverter:
    """测试ExcelPromptConverter类"""

    @pytest.fixture
    def converter(self, tmp_path):
        """创建测试用的converter实例"""
        project_root = tmp_path / "project"
        project_root.mkdir()
        
        library_dir = project_root / "prompt-library"
        library_dir.mkdir()
        
        excel_path = tmp_path / "test.xlsx"
        
        return ExcelPromptConverter(
            project_root=project_root,
            prompt_library_dir=library_dir,
            excel_path=excel_path,
            category_name="test-category"
        )

    def test_init(self, converter):
        """测试初始化"""
        assert converter.category_name == "test-category"
        assert converter.prompts_info_by_sheet == {}
        assert converter.tools == []
        assert converter.social == []
        assert converter.wallets == {}

    def test_sanitize_filename(self, converter):
        """测试文件名清理"""
        # 测试基本清理
        assert converter._sanitize_filename("Test File") == "Test_File"
        
        # 测试移除特殊字符
        assert converter._sanitize_filename('Test/File:Name*?') == "TestFileName"
        
        # 测试长度限制
        long_name = "a" * 100
        sanitized = converter._sanitize_filename(long_name, max_length=50)
        assert len(sanitized) <= 50
        
        # 测试空字符串
        assert converter._sanitize_filename("") == "untitled"

    def test_extract_title(self, converter):
        """测试提取标题"""
        contents = ["This is a test prompt\nWith multiple lines"]
        title = converter._extract_title(contents)
        
        assert "This_is_a_test" in title
        
        # 测试空内容
        assert converter._extract_title([]) == "untitled"
        assert converter._extract_title([""]) == "untitled"

    def test_load_config_no_file(self, converter):
        """测试加载不存在的配置文件"""
        config = converter._load_config(None)
        assert config == {}

    def test_ensure_dirs(self, converter):
        """测试确保目录存在"""
        converter._ensure_dirs()
        
        assert converter.prompts_dir.exists()
        assert converter.category_dir.exists()
        assert converter.docs_dir.exists()


class TestDocsToExcel:
    """测试docs_to_excel.py中的函数"""

    def test_extract_rc_valid_filename(self):
        """测试从文件名提取行列号"""
        result = extract_rc("(1,2)_test_prompt.md")
        
        assert result is not None
        assert result == (1, 2)

    def test_extract_rc_invalid_filename(self):
        """测试无效文件名"""
        assert extract_rc("invalid_filename.md") is None
        assert extract_rc("(1)_missing_column.md") is None
        assert extract_rc("not_a_prompt.md") is None

    def test_extract_rc_large_numbers(self):
        """测试大行列号"""
        result = extract_rc("(100,200)_large_numbers.md")
        
        assert result is not None
        assert result == (100, 200)

    def test_list_sheet_folders(self, tmp_path):
        """测试列出工作表文件夹"""
        prompts_root = tmp_path / "prompts"
        prompts_root.mkdir()
        
        # 创建测试文件夹
        folder1 = prompts_root / "(1)_sheet1"
        folder1.mkdir()
        
        folder2 = prompts_root / "(2)_sheet2"
        folder2.mkdir()
        
        # 创建legacy文件夹（应该被跳过）
        legacy = prompts_root / "prompt-category"
        legacy.mkdir()
        
        # 创建文件（应该被跳过）
        (prompts_root / "file.txt").touch()
        
        sheets = list_sheet_folders(prompts_root)
        
        assert len(sheets) == 2
        assert "(1)_sheet1" in sheets
        assert "(2)_sheet2" in sheets
        assert "prompt-category" not in sheets


class TestCandidate:
    """测试Candidate数据类"""

    def test_candidate_creation(self):
        """测试创建Candidate实例"""
        path = Path("/test/path")
        candidate = Candidate(
            index=1,
            kind="excel",
            path=path,
            label="Test Label"
        )
        
        assert candidate.index == 1
        assert candidate.kind == "excel"
        assert candidate.path == path
        assert candidate.label == "Test Label"

    def test_candidate_with_docs(self):
        """测试docs类型的Candidate"""
        path = Path("/test/docs")
        candidate = Candidate(
            index=2,
            kind="docs",
            path=path,
            label="[Docs] test_docs"
        )
        
        assert candidate.kind == "docs"
        assert candidate.index == 2
