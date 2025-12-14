#!/usr/bin/env python3
"""
测试快速备份工具的所有方法
"""
import pytest
import tempfile
import tarfile
from pathlib import Path
import sys

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from backups.快速备份 import GitignoreFilter, create_backup


class TestGitignoreFilter:
    """测试GitignoreFilter类的所有方法"""

    def test_init(self, tmp_path):
        """测试初始化方法"""
        gitignore_file = tmp_path / ".gitignore"
        gitignore_file.write_text("*.pyc\n__pycache__/\n")
        
        filter_obj = GitignoreFilter(gitignore_file, tmp_path)
        
        assert filter_obj.project_root == tmp_path
        assert len(filter_obj.rules) == 2

    def test_load_gitignore_with_comments(self, tmp_path):
        """测试加载包含注释的.gitignore文件"""
        gitignore_file = tmp_path / ".gitignore"
        gitignore_file.write_text(
            "# This is a comment\n"
            "*.pyc\n"
            "\n"  # 空行
            "# Another comment\n"
            "__pycache__/\n"
        )
        
        filter_obj = GitignoreFilter(gitignore_file, tmp_path)
        assert len(filter_obj.rules) == 2

    def test_load_gitignore_with_negation(self, tmp_path):
        """测试加载包含取反规则的.gitignore文件"""
        gitignore_file = tmp_path / ".gitignore"
        gitignore_file.write_text(
            "*.log\n"
            "!important.log\n"
        )
        
        filter_obj = GitignoreFilter(gitignore_file, tmp_path)
        assert len(filter_obj.rules) == 2
        assert filter_obj.rules[1]["negate"] is True

    def test_load_nonexistent_gitignore(self, tmp_path):
        """测试加载不存在的.gitignore文件"""
        gitignore_file = tmp_path / ".gitignore"
        filter_obj = GitignoreFilter(gitignore_file, tmp_path)
        assert len(filter_obj.rules) == 0

    def test_match_rule_simple_pattern(self, tmp_path):
        """测试简单模式匹配"""
        gitignore_file = tmp_path / ".gitignore"
        gitignore_file.write_text("*.pyc\n")
        
        filter_obj = GitignoreFilter(gitignore_file, tmp_path)
        rule = filter_obj.rules[0]
        
        assert filter_obj._match_rule(rule, "test.pyc", False) is True
        assert filter_obj._match_rule(rule, "test.py", False) is False

    def test_match_rule_directory_pattern(self, tmp_path):
        """测试目录模式匹配"""
        gitignore_file = tmp_path / ".gitignore"
        gitignore_file.write_text("__pycache__/\n")
        
        filter_obj = GitignoreFilter(gitignore_file, tmp_path)
        rule = filter_obj.rules[0]
        
        assert filter_obj._match_rule(rule, "__pycache__", True) is True
        assert filter_obj._match_rule(rule, "__pycache__/test.pyc", True) is True

    def test_match_rule_with_slash(self, tmp_path):
        """测试带斜杠的模式匹配"""
        gitignore_file = tmp_path / ".gitignore"
        gitignore_file.write_text("build/*.o\n")
        
        filter_obj = GitignoreFilter(gitignore_file, tmp_path)
        rule = filter_obj.rules[0]
        
        assert filter_obj._match_rule(rule, "build/test.o", False) is True
        assert filter_obj._match_rule(rule, "src/build/test.o", False) is False

    def test_should_exclude_basic(self, tmp_path):
        """测试基本的排除逻辑"""
        gitignore_file = tmp_path / ".gitignore"
        gitignore_file.write_text("*.pyc\n__pycache__/\n")
        
        filter_obj = GitignoreFilter(gitignore_file, tmp_path)
        
        test_file = tmp_path / "test.pyc"
        test_file.touch()
        assert filter_obj.should_exclude(test_file, False) is True
        
        py_file = tmp_path / "test.py"
        py_file.touch()
        assert filter_obj.should_exclude(py_file, False) is False

    def test_should_exclude_with_negation(self, tmp_path):
        """测试带取反规则的排除逻辑"""
        gitignore_file = tmp_path / ".gitignore"
        gitignore_file.write_text(
            "*.log\n"
            "!important.log\n"
        )
        
        filter_obj = GitignoreFilter(gitignore_file, tmp_path)
        
        normal_log = tmp_path / "test.log"
        normal_log.touch()
        assert filter_obj.should_exclude(normal_log, False) is True
        
        important_log = tmp_path / "important.log"
        important_log.touch()
        assert filter_obj.should_exclude(important_log, False) is False

    def test_should_exclude_directory(self, tmp_path):
        """测试目录排除"""
        gitignore_file = tmp_path / ".gitignore"
        gitignore_file.write_text("node_modules/\n")
        
        filter_obj = GitignoreFilter(gitignore_file, tmp_path)
        
        node_dir = tmp_path / "node_modules"
        node_dir.mkdir()
        assert filter_obj.should_exclude(node_dir, True) is True


class TestCreateBackup:
    """测试create_backup函数"""

    def test_create_backup_success(self, tmp_path):
        """测试成功创建备份"""
        # 创建测试文件
        test_file = tmp_path / "test.txt"
        test_file.write_text("Hello, World!")
        
        # 创建.gitignore
        gitignore_file = tmp_path / ".gitignore"
        gitignore_file.write_text("*.pyc\n")
        
        # 创建过滤器
        filter_obj = GitignoreFilter(gitignore_file, tmp_path)
        
        # 输出文件
        output_file = tmp_path / "backup.tar.gz"
        
        # 创建备份
        success = create_backup(tmp_path, output_file, filter_obj)
        
        assert success is True
        assert output_file.exists()
        
        # 验证备份内容
        with tarfile.open(output_file, 'r:gz') as tar:
            names = tar.getnames()
            assert "test.txt" in names

    def test_create_backup_excludes_files(self, tmp_path):
        """测试备份排除指定文件"""
        # 创建测试文件
        included_file = tmp_path / "include.txt"
        included_file.write_text("Include me")
        
        excluded_file = tmp_path / "exclude.pyc"
        excluded_file.write_text("Exclude me")
        
        # 创建.gitignore
        gitignore_file = tmp_path / ".gitignore"
        gitignore_file.write_text("*.pyc\n")
        
        # 创建过滤器
        filter_obj = GitignoreFilter(gitignore_file, tmp_path)
        
        # 输出文件
        output_file = tmp_path / "backup.tar.gz"
        
        # 创建备份
        success = create_backup(tmp_path, output_file, filter_obj)
        
        assert success is True
        
        # 验证备份内容
        with tarfile.open(output_file, 'r:gz') as tar:
            names = tar.getnames()
            assert "include.txt" in names
            assert "exclude.pyc" not in names

    def test_create_backup_with_subdirectories(self, tmp_path):
        """测试带子目录的备份"""
        # 创建子目录和文件
        subdir = tmp_path / "subdir"
        subdir.mkdir()
        
        file_in_subdir = subdir / "test.txt"
        file_in_subdir.write_text("In subdir")
        
        # 创建.gitignore
        gitignore_file = tmp_path / ".gitignore"
        gitignore_file.write_text("")
        
        # 创建过滤器
        filter_obj = GitignoreFilter(gitignore_file, tmp_path)
        
        # 输出文件
        output_file = tmp_path / "backup.tar.gz"
        
        # 创建备份
        success = create_backup(tmp_path, output_file, filter_obj)
        
        assert success is True
        
        # 验证备份内容
        with tarfile.open(output_file, 'r:gz') as tar:
            names = tar.getnames()
            assert "subdir/test.txt" in names

    def test_create_backup_excludes_git_directory(self, tmp_path):
        """测试备份排除.git目录"""
        # 创建.git目录
        git_dir = tmp_path / ".git"
        git_dir.mkdir()
        git_file = git_dir / "config"
        git_file.write_text("git config")
        
        # 创建普通文件
        normal_file = tmp_path / "normal.txt"
        normal_file.write_text("Normal file")
        
        # 创建.gitignore
        gitignore_file = tmp_path / ".gitignore"
        gitignore_file.write_text("")
        
        # 创建过滤器
        filter_obj = GitignoreFilter(gitignore_file, tmp_path)
        
        # 输出文件
        output_file = tmp_path / "backup.tar.gz"
        
        # 创建备份
        success = create_backup(tmp_path, output_file, filter_obj)
        
        assert success is True
        
        # 验证备份内容
        with tarfile.open(output_file, 'r:gz') as tar:
            names = tar.getnames()
            assert "normal.txt" in names
            assert ".git/config" not in names
