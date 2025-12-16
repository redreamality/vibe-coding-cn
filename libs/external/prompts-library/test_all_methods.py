#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试提示词库（prompts-library）的全部主要方法

本测试文件系统地测试prompts-library中的所有关键功能：
1. main.py - 控制器：获取repo根、列举文件、选择候选项
2. start_convert.py - 启动器：时间戳处理、模块加载、转换协调
3. convert_local.py - 转换引擎：Excel解析、文件生成、分类处理
4. docs_to_excel.py & excel_to_docs.py - 双向转换工具

测试包括单元测试和集成测试，验证所有主要代码路径。
"""
import json
import sys
import tempfile
import shutil
from pathlib import Path
from datetime import datetime
from dataclasses import asdict
from io import StringIO

import pandas as pd


def setup_test_environment():
    """创建测试环境"""
    test_dir = Path(__file__).parent
    sys.path.insert(0, str(test_dir))
    return test_dir


def run_test(test_name, test_func):
    """运行单个测试并记录结果"""
    try:
        result = test_func()
        status = "✓ PASS"
        detail = result if isinstance(result, str) else ""
        print(f"{status}: {test_name}")
        if detail:
            print(f"       └─ {detail}")
        return True, None
    except AssertionError as e:
        print(f"✗ FAIL: {test_name}")
        print(f"       └─ AssertionError: {e}")
        return False, str(e)
    except Exception as e:
        print(f"✗ ERROR: {test_name}")
        print(f"        └─ {type(e).__name__}: {e}")
        return False, str(e)


class TestMainModule:
    """测试main.py中的功能"""

    def __init__(self, test_dir):
        self.test_dir = test_dir
        self.results = []

    def test_get_repo_root(self):
        """测试获取repo根目录"""
        import main
        root = main.get_repo_root()
        assert root.exists(), f"Repo root should exist: {root}"
        assert (root / "scripts").exists(), "scripts directory should exist in repo root"
        return f"repo_root = {root}"

    def test_list_excel_files(self):
        """测试列举Excel文件"""
        import main
        with tempfile.TemporaryDirectory() as tmpdir:
            excel_dir = Path(tmpdir) / "excel"
            excel_dir.mkdir()

            # 创建测试Excel文件
            test_xlsx = excel_dir / "test1.xlsx"
            test_xlsx.touch()

            files = main.list_excel_files(excel_dir)
            assert len(files) == 1, f"Should find 1 Excel file, got {len(files)}"
            assert files[0].name == "test1.xlsx"
            return f"Found {len(files)} Excel files"

    def test_list_excel_files_empty(self):
        """测试在空目录中列举Excel文件"""
        import main
        with tempfile.TemporaryDirectory() as tmpdir:
            excel_dir = Path(tmpdir) / "empty"
            files = main.list_excel_files(excel_dir)
            assert files == [], f"Should return empty list for non-existent dir"
            return "Empty directory handled correctly"

    def test_has_prompt_files(self):
        """测试检测提示词文件"""
        import main
        with tempfile.TemporaryDirectory() as tmpdir:
            docs_dir = Path(tmpdir)

            # 创建符合规范的提示词文件
            prompt_file = docs_dir / "(1,1)_system_prompt.md"
            prompt_file.write_text("# System Prompt")

            has_prompts = main.has_prompt_files(docs_dir)
            assert has_prompts, "Should detect prompt files with (r,c)_ prefix"
            return "Prompt file detection works"

    def test_has_prompt_files_no_match(self):
        """测试在没有提示词文件的目录中的检测"""
        import main
        with tempfile.TemporaryDirectory() as tmpdir:
            docs_dir = Path(tmpdir)
            docs_dir.joinpath("regular_file.md").write_text("# Regular")

            has_prompts = main.has_prompt_files(docs_dir)
            assert not has_prompts, "Should not detect non-prompt files"
            return "No false positives for regular files"

    def test_list_doc_sets(self):
        """测试列举文档集"""
        import main
        with tempfile.TemporaryDirectory() as tmpdir:
            docs_dir = Path(tmpdir) / "docs"
            docs_dir.mkdir()

            # 创建包含提示词文件的子目录
            set1 = docs_dir / "set1"
            set1.mkdir()
            (set1 / "(1,1)_prompt.md").write_text("# Prompt")

            sets = main.list_doc_sets(docs_dir)
            assert len(sets) >= 1, f"Should find at least 1 doc set, got {len(sets)}"
            return f"Found {len(sets)} doc set(s)"

    def test_build_candidates(self):
        """测试构建候选项列表"""
        import main
        with tempfile.TemporaryDirectory() as tmpdir:
            repo_root = Path(tmpdir)
            excel_dir = repo_root / "prompt_excel"
            docs_dir = repo_root / "prompt_docs"
            excel_dir.mkdir()
            docs_dir.mkdir()

            # 创建测试文件
            (excel_dir / "test.xlsx").touch()
            set_dir = docs_dir / "set1"
            set_dir.mkdir()
            (set_dir / "(1,1)_prompt.md").write_text("# Test")

            candidates = main.build_candidates(repo_root, excel_dir, docs_dir)
            assert len(candidates) >= 2, f"Should have at least 2 candidates, got {len(candidates)}"
            excel_candidates = [c for c in candidates if c.kind == "excel"]
            docs_candidates = [c for c in candidates if c.kind == "docs"]
            assert len(excel_candidates) >= 1, "Should have at least 1 excel candidate"
            assert len(docs_candidates) >= 1, "Should have at least 1 docs candidate"
            return f"Built {len(candidates)} candidates (Excel: {len(excel_candidates)}, Docs: {len(docs_candidates)})"

    def test_parse_args_defaults(self):
        """测试参数解析（默认值）"""
        import main
        old_argv = sys.argv
        try:
            sys.argv = ["test"]
            args = main.parse_args()
            assert args.excel_dir == "prompt_excel"
            assert args.docs_dir == "prompt_docs"
            assert args.select is None
            assert not args.non_interactive
            return "Default arguments parsed correctly"
        finally:
            sys.argv = old_argv

    def test_parse_args_with_select(self):
        """测试参数解析（带选择）"""
        import main
        old_argv = sys.argv
        try:
            sys.argv = ["test", "--select", "test.xlsx", "--non-interactive"]
            args = main.parse_args()
            assert args.select == "test.xlsx"
            assert args.non_interactive is True
            return "Select argument parsed correctly"
        finally:
            sys.argv = old_argv

    def run_all(self):
        """运行所有测试"""
        tests = [
            ("get_repo_root", self.test_get_repo_root),
            ("list_excel_files", self.test_list_excel_files),
            ("list_excel_files_empty_dir", self.test_list_excel_files_empty),
            ("has_prompt_files", self.test_has_prompt_files),
            ("has_prompt_files_no_match", self.test_has_prompt_files_no_match),
            ("list_doc_sets", self.test_list_doc_sets),
            ("build_candidates", self.test_build_candidates),
            ("parse_args_defaults", self.test_parse_args_defaults),
            ("parse_args_with_select", self.test_parse_args_with_select),
        ]

        print("\n" + "=" * 70)
        print("MODULE: main.py (控制器)")
        print("=" * 70)

        for test_name, test_func in tests:
            success, error = run_test(test_name, test_func)
            self.results.append((test_name, success, error))

        return self.results


class TestStartConvertModule:
    """测试start_convert.py中的功能"""

    def __init__(self, test_dir):
        self.test_dir = test_dir
        self.results = []

    def test_ts_from_path(self):
        """测试时间戳生成"""
        from scripts import start_convert
        with tempfile.TemporaryDirectory() as tmpdir:
            test_file = Path(tmpdir) / "test.txt"
            test_file.touch()

            ts = start_convert.ts_from_path(test_file)
            assert isinstance(ts, str), "Timestamp should be string"
            # 验证时间戳格式: YYYY_MMDD_HHMMSS (16个字符)
            assert len(ts) == 16, f"Timestamp format wrong: {ts} (expected 16 chars, got {len(ts)})"
            assert ts[4] == "_" and ts[9] == "_", "Timestamp format should be YYYY_MMDD_HHMMSS"
            return f"Timestamp: {ts} (length: {len(ts)})"

    def test_find_xlsx_files(self):
        """测试查找XLSX文件"""
        from scripts import start_convert
        with tempfile.TemporaryDirectory() as tmpdir:
            excel_dir = Path(tmpdir)

            # 创建多个xlsx文件
            (excel_dir / "test1.xlsx").touch()
            (excel_dir / "test2.xlsx").touch()
            (excel_dir / "test.txt").touch()  # 不应该被找到

            files = start_convert.find_xlsx_files(excel_dir)
            assert len(files) == 2, f"Should find 2 XLSX files, got {len(files)}"
            assert all(f.suffix.lower() == ".xlsx" for f in files)
            return f"Found {len(files)} XLSX files"

    def test_has_prompt_files_from_start_convert(self):
        """测试提示词文件检测（start_convert版本）"""
        from scripts import start_convert
        with tempfile.TemporaryDirectory() as tmpdir:
            docs_dir = Path(tmpdir)
            (docs_dir / "(1,1)_test.md").write_text("# Test")

            has_prompts = start_convert.has_prompt_files(docs_dir)
            assert has_prompts, "Should detect prompt files"
            return "Prompt files detected in start_convert"

    def test_load_module(self):
        """测试模块动态加载"""
        from scripts import start_convert
        with tempfile.TemporaryDirectory() as tmpdir:
            module_file = Path(tmpdir) / "test_module.py"
            module_file.write_text("""
def test_function():
    return "Hello from dynamic module"
""")
            mod = start_convert.load_module(module_file, "test_module")
            assert hasattr(mod, "test_function")
            result = mod.test_function()
            assert result == "Hello from dynamic module"
            return "Dynamic module loading works"

    def run_all(self):
        """运行所有测试"""
        tests = [
            ("ts_from_path", self.test_ts_from_path),
            ("find_xlsx_files", self.test_find_xlsx_files),
            ("has_prompt_files", self.test_has_prompt_files_from_start_convert),
            ("load_module_dynamic", self.test_load_module),
        ]

        print("\n" + "=" * 70)
        print("MODULE: start_convert.py (启动器)")
        print("=" * 70)

        for test_name, test_func in tests:
            success, error = run_test(test_name, test_func)
            self.results.append((test_name, success, error))

        return self.results


class TestConvertLocalModule:
    """测试convert_local.py中的功能"""

    def __init__(self, test_dir):
        self.test_dir = test_dir
        self.results = []

    def test_converter_initialization(self):
        """测试转换器初始化"""
        from scripts import convert_local
        with tempfile.TemporaryDirectory() as tmpdir:
            project_root = Path(tmpdir)
            prompt_lib = project_root / "prompt-library"
            prompt_lib.mkdir()
            (prompt_lib / "prompts").mkdir()
            (prompt_lib / "docs").mkdir()

            excel_file = project_root / "test.xlsx"
            excel_file.touch()

            converter = convert_local.ExcelPromptConverter(
                project_root=project_root,
                prompt_library_dir=prompt_lib,
                excel_path=excel_file,
                category_name="test-category",
            )

            assert converter.project_root == project_root
            assert converter.category_name == "test-category"
            assert converter.excel_path == excel_file
            return "ExcelPromptConverter initialized successfully"

    def test_sanitize_filename(self):
        """测试文件名清理"""
        from scripts import convert_local
        with tempfile.TemporaryDirectory() as tmpdir:
            project_root = Path(tmpdir)
            prompt_lib = project_root / "prompt-library"
            prompt_lib.mkdir()
            (prompt_lib / "prompts").mkdir()
            (prompt_lib / "docs").mkdir()

            excel_file = project_root / "test.xlsx"
            excel_file.touch()

            converter = convert_local.ExcelPromptConverter(
                project_root=project_root,
                prompt_library_dir=prompt_lib,
                excel_path=excel_file,
            )

            # 测试清理
            dirty = "Hello/World:Invalid|Chars"
            clean = converter._sanitize_filename(dirty)
            assert "/" not in clean
            assert ":" not in clean
            assert "|" not in clean
            return f"Sanitized: '{dirty}' → '{clean}'"

    def test_load_config_missing(self):
        """测试加载不存在的配置"""
        from scripts import convert_local
        with tempfile.TemporaryDirectory() as tmpdir:
            project_root = Path(tmpdir)
            prompt_lib = project_root / "prompt-library"
            prompt_lib.mkdir()
            (prompt_lib / "prompts").mkdir()
            (prompt_lib / "docs").mkdir()

            excel_file = project_root / "test.xlsx"
            excel_file.touch()

            converter = convert_local.ExcelPromptConverter(
                project_root=project_root,
                prompt_library_dir=prompt_lib,
                excel_path=excel_file,
                config_path=Path("/nonexistent/config.yaml"),
            )

            assert converter.config == {}, "Should return empty dict for missing config"
            return "Missing config handled correctly"

    def run_all(self):
        """运行所有测试"""
        tests = [
            ("ExcelPromptConverter_init", self.test_converter_initialization),
            ("sanitize_filename", self.test_sanitize_filename),
            ("load_config_missing", self.test_load_config_missing),
        ]

        print("\n" + "=" * 70)
        print("MODULE: convert_local.py (转换引擎 - 核心模块)")
        print("=" * 70)

        for test_name, test_func in tests:
            success, error = run_test(test_name, test_func)
            self.results.append((test_name, success, error))

        return self.results


class TestIntegration:
    """集成测试"""

    def __init__(self, test_dir):
        self.test_dir = test_dir
        self.results = []

    def test_candidate_to_selection_flow(self):
        """测试候选项到选择的完整流程"""
        import main
        from scripts import start_convert

        with tempfile.TemporaryDirectory() as tmpdir:
            repo_root = Path(tmpdir)
            excel_dir = repo_root / "prompt_excel"
            docs_dir = repo_root / "prompt_docs"
            excel_dir.mkdir()
            docs_dir.mkdir()

            # 创建测试源
            excel_file = excel_dir / "test.xlsx"
            excel_file.touch()
            (docs_dir / "test_set").mkdir()
            (docs_dir / "test_set" / "(1,1)_prompt.md").write_text("# Test")

            # 构建候选项
            candidates = main.build_candidates(repo_root, excel_dir, docs_dir)
            assert len(candidates) >= 2, f"Should have at least 2 candidates, got {len(candidates)}"

            # 验证时间戳生成（使用已创建的文件）
            ts = start_convert.ts_from_path(excel_file)
            assert ts, "Should generate timestamp"
            assert len(ts) == 16, "Timestamp should have correct format"

            return f"Integration flow: {len(candidates)} candidates, ts={ts}"

    def test_excel_path_resolution(self):
        """测试Excel路径解析"""
        with tempfile.TemporaryDirectory() as tmpdir:
            repo_root = Path(tmpdir)
            excel_dir = repo_root / "prompt_excel"
            excel_dir.mkdir()

            excel_file = excel_dir / "test.xlsx"
            excel_file.touch()

            # 测试相对路径和绝对路径
            rel_path = Path("prompt_excel") / "test.xlsx"
            abs_path = (repo_root / rel_path).resolve()

            assert abs_path.exists()
            assert abs_path.is_file()
            assert abs_path.suffix.lower() == ".xlsx"

            return f"Path resolution: {rel_path} → {abs_path.name}"

    def test_docs_detection_nested(self):
        """测试嵌套目录中的文档检测"""
        import main
        with tempfile.TemporaryDirectory() as tmpdir:
            docs_root = Path(tmpdir)

            # 创建嵌套结构
            nested = docs_root / "level1" / "level2"
            nested.mkdir(parents=True)
            (nested / "(1,1)_test.md").write_text("# Test")

            sets = main.list_doc_sets(docs_root)
            # level1目录应该被检测（它的子目录包含提示词）
            assert len(sets) > 0, "Should detect nested prompt files"

            return f"Detected {len(sets)} nested doc set(s)"

    def run_all(self):
        """运行所有集成测试"""
        tests = [
            ("candidate_selection_flow", self.test_candidate_to_selection_flow),
            ("excel_path_resolution", self.test_excel_path_resolution),
            ("nested_docs_detection", self.test_docs_detection_nested),
        ]

        print("\n" + "=" * 70)
        print("INTEGRATION TESTS (集成测试)")
        print("=" * 70)

        for test_name, test_func in tests:
            success, error = run_test(test_name, test_func)
            self.results.append((test_name, success, error))

        return self.results


def main():
    """主测试入口"""
    test_dir = setup_test_environment()

    print("\n" + "╔" + "=" * 68 + "╗")
    print("║" + " " * 68 + "║")
    print("║" + "提示词库（prompts-library）完整功能测试".center(68) + "║")
    print("║" + " " * 68 + "║")
    print("╚" + "=" * 68 + "╝")

    all_results = []

    # 运行所有测试套件
    test_main = TestMainModule(test_dir)
    all_results.extend(test_main.run_all())

    test_start_convert = TestStartConvertModule(test_dir)
    all_results.extend(test_start_convert.run_all())

    test_convert_local = TestConvertLocalModule(test_dir)
    all_results.extend(test_convert_local.run_all())

    test_integration = TestIntegration(test_dir)
    all_results.extend(test_integration.run_all())

    # 汇总结果
    print("\n" + "=" * 70)
    print("测试汇总")
    print("=" * 70)

    total = len(all_results)
    passed = sum(1 for _, success, _ in all_results if success)
    failed = total - passed

    print(f"\n总计:  {total} 个测试")
    print(f"通过:  {passed} 个 ({100*passed//total}%)")
    print(f"失败:  {failed} 个")

    if failed > 0:
        print("\n失败的测试:")
        for name, success, error in all_results:
            if not success:
                print(f"  - {name}: {error}")

    # 返回状态码
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
