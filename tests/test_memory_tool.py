#!/usr/bin/env python3
"""
测试Claude memory_tool的所有方法
"""
import pytest
from pathlib import Path
import sys
import shutil

sys.path.insert(0, str(Path(__file__).parent.parent / "skills" / "claude-cookbooks" / "scripts"))

from memory_tool import MemoryToolHandler


class TestMemoryToolHandler:
    """测试MemoryToolHandler类的所有方法"""

    @pytest.fixture
    def handler(self, tmp_path):
        """创建测试用的handler实例"""
        return MemoryToolHandler(base_path=str(tmp_path))

    def test_init(self, tmp_path):
        """测试初始化方法"""
        handler = MemoryToolHandler(base_path=str(tmp_path))
        
        assert handler.base_path == tmp_path.resolve()
        assert handler.memory_root == tmp_path.resolve() / "memories"
        assert handler.memory_root.exists()

    def test_validate_path_success(self, handler):
        """测试路径验证成功的情况"""
        path = "/memories/test.txt"
        validated = handler._validate_path(path)
        
        assert validated.is_relative_to(handler.memory_root)

    def test_validate_path_without_memories_prefix(self, handler):
        """测试不带/memories前缀的路径"""
        with pytest.raises(ValueError, match="Path must start with /memories"):
            handler._validate_path("/invalid/path.txt")

    def test_validate_path_traversal_attack(self, handler):
        """测试目录遍历攻击"""
        with pytest.raises(ValueError, match="would escape /memories directory"):
            handler._validate_path("/memories/../../../etc/passwd")

    def test_validate_path_root_memories(self, handler):
        """测试/memories根路径"""
        validated = handler._validate_path("/memories")
        assert validated == handler.memory_root.resolve()

    def test_execute_unknown_command(self, handler):
        """测试执行未知命令"""
        result = handler.execute(command="unknown")
        assert "error" in result
        assert "Unknown command" in result["error"]

    def test_view_directory(self, handler):
        """测试查看目录内容"""
        # 创建测试文件
        test_file = handler.memory_root / "test.txt"
        test_file.write_text("Hello")
        
        result = handler.execute(command="view", path="/memories")
        
        assert "success" in result
        assert "test.txt" in result["success"]

    def test_view_empty_directory(self, handler):
        """测试查看空目录"""
        # 创建空子目录
        empty_dir = handler.memory_root / "empty"
        empty_dir.mkdir()
        
        result = handler.execute(command="view", path="/memories/empty")
        
        assert "success" in result
        assert "(empty)" in result["success"]

    def test_view_file(self, handler):
        """测试查看文件内容"""
        # 创建测试文件
        test_file = handler.memory_root / "test.txt"
        test_file.write_text("Line 1\nLine 2\nLine 3")
        
        result = handler.execute(command="view", path="/memories/test.txt")
        
        assert "success" in result
        assert "Line 1" in result["success"]
        assert "Line 2" in result["success"]

    def test_view_file_with_range(self, handler):
        """测试查看文件的指定行范围"""
        # 创建测试文件
        test_file = handler.memory_root / "test.txt"
        test_file.write_text("Line 1\nLine 2\nLine 3\nLine 4\nLine 5")
        
        result = handler.execute(command="view", path="/memories/test.txt", view_range=[2, 4])
        
        assert "success" in result
        assert "Line 2" in result["success"]
        assert "Line 3" in result["success"]
        assert "Line 1" not in result["success"]

    def test_view_nonexistent_path(self, handler):
        """测试查看不存在的路径"""
        result = handler.execute(command="view", path="/memories/nonexistent.txt")
        
        assert "error" in result
        assert "Path not found" in result["error"]

    def test_view_without_path(self, handler):
        """测试查看命令缺少path参数"""
        result = handler.execute(command="view")
        
        assert "error" in result
        assert "Missing required parameter: path" in result["error"]

    def test_create_file(self, handler):
        """测试创建文件"""
        result = handler.execute(
            command="create",
            path="/memories/new.txt",
            file_text="Hello, World!"
        )
        
        assert "success" in result
        
        # 验证文件已创建
        created_file = handler.memory_root / "new.txt"
        assert created_file.exists()
        assert created_file.read_text() == "Hello, World!"

    def test_create_file_with_subdirectory(self, handler):
        """测试在子目录中创建文件"""
        result = handler.execute(
            command="create",
            path="/memories/subdir/new.txt",
            file_text="Test content"
        )
        
        assert "success" in result
        
        # 验证文件已创建
        created_file = handler.memory_root / "subdir" / "new.txt"
        assert created_file.exists()

    def test_create_file_invalid_extension(self, handler):
        """测试创建不支持的文件类型"""
        result = handler.execute(
            command="create",
            path="/memories/binary.exe",
            file_text="content"
        )
        
        assert "error" in result
        assert "Only text files are supported" in result["error"]

    def test_create_without_path(self, handler):
        """测试创建文件缺少path参数"""
        result = handler.execute(command="create", file_text="content")
        
        assert "error" in result
        assert "Missing required parameter: path" in result["error"]

    def test_str_replace_success(self, handler):
        """测试字符串替换成功"""
        # 创建测试文件
        test_file = handler.memory_root / "test.txt"
        test_file.write_text("Hello, World!")
        
        result = handler.execute(
            command="str_replace",
            path="/memories/test.txt",
            old_str="World",
            new_str="Python"
        )
        
        assert "success" in result
        assert test_file.read_text() == "Hello, Python!"

    def test_str_replace_string_not_found(self, handler):
        """测试替换不存在的字符串"""
        # 创建测试文件
        test_file = handler.memory_root / "test.txt"
        test_file.write_text("Hello, World!")
        
        result = handler.execute(
            command="str_replace",
            path="/memories/test.txt",
            old_str="NotFound",
            new_str="Python"
        )
        
        assert "error" in result
        assert "String not found" in result["error"]

    def test_str_replace_multiple_occurrences(self, handler):
        """测试替换多次出现的字符串"""
        # 创建测试文件
        test_file = handler.memory_root / "test.txt"
        test_file.write_text("Hello Hello Hello")
        
        result = handler.execute(
            command="str_replace",
            path="/memories/test.txt",
            old_str="Hello",
            new_str="Hi"
        )
        
        assert "error" in result
        assert "appears" in result["error"]
        assert "times" in result["error"]

    def test_str_replace_file_not_found(self, handler):
        """测试替换不存在的文件"""
        result = handler.execute(
            command="str_replace",
            path="/memories/nonexistent.txt",
            old_str="old",
            new_str="new"
        )
        
        assert "error" in result
        assert "File not found" in result["error"]

    def test_insert_text(self, handler):
        """测试插入文本"""
        # 创建测试文件
        test_file = handler.memory_root / "test.txt"
        test_file.write_text("Line 1\nLine 2\nLine 3")
        
        result = handler.execute(
            command="insert",
            path="/memories/test.txt",
            insert_line=1,
            insert_text="Inserted Line"
        )
        
        assert "success" in result
        
        content = test_file.read_text()
        lines = content.splitlines()
        assert lines[1] == "Inserted Line"

    def test_insert_at_beginning(self, handler):
        """测试在文件开头插入"""
        # 创建测试文件
        test_file = handler.memory_root / "test.txt"
        test_file.write_text("Line 1\nLine 2")
        
        result = handler.execute(
            command="insert",
            path="/memories/test.txt",
            insert_line=0,
            insert_text="New First Line"
        )
        
        assert "success" in result
        
        content = test_file.read_text()
        lines = content.splitlines()
        assert lines[0] == "New First Line"

    def test_insert_invalid_line_number(self, handler):
        """测试插入到无效的行号"""
        # 创建测试文件
        test_file = handler.memory_root / "test.txt"
        test_file.write_text("Line 1\nLine 2")
        
        result = handler.execute(
            command="insert",
            path="/memories/test.txt",
            insert_line=100,
            insert_text="Invalid"
        )
        
        assert "error" in result
        assert "Invalid insert_line" in result["error"]

    def test_delete_file(self, handler):
        """测试删除文件"""
        # 创建测试文件
        test_file = handler.memory_root / "delete_me.txt"
        test_file.write_text("Delete this")
        
        result = handler.execute(command="delete", path="/memories/delete_me.txt")
        
        assert "success" in result
        assert not test_file.exists()

    def test_delete_directory(self, handler):
        """测试删除目录"""
        # 创建测试目录
        test_dir = handler.memory_root / "delete_dir"
        test_dir.mkdir()
        (test_dir / "file.txt").write_text("content")
        
        result = handler.execute(command="delete", path="/memories/delete_dir")
        
        assert "success" in result
        assert not test_dir.exists()

    def test_delete_root_memories(self, handler):
        """测试删除/memories根目录"""
        result = handler.execute(command="delete", path="/memories")
        
        assert "error" in result
        assert "Cannot delete the /memories directory itself" in result["error"]

    def test_delete_nonexistent(self, handler):
        """测试删除不存在的路径"""
        result = handler.execute(command="delete", path="/memories/nonexistent.txt")
        
        assert "error" in result
        assert "Path not found" in result["error"]

    def test_rename_file(self, handler):
        """测试重命名文件"""
        # 创建测试文件
        old_file = handler.memory_root / "old_name.txt"
        old_file.write_text("content")
        
        result = handler.execute(
            command="rename",
            old_path="/memories/old_name.txt",
            new_path="/memories/new_name.txt"
        )
        
        assert "success" in result
        assert not old_file.exists()
        
        new_file = handler.memory_root / "new_name.txt"
        assert new_file.exists()
        assert new_file.read_text() == "content"

    def test_rename_to_subdirectory(self, handler):
        """测试移动文件到子目录"""
        # 创建测试文件
        old_file = handler.memory_root / "file.txt"
        old_file.write_text("content")
        
        result = handler.execute(
            command="rename",
            old_path="/memories/file.txt",
            new_path="/memories/subdir/file.txt"
        )
        
        assert "success" in result
        
        new_file = handler.memory_root / "subdir" / "file.txt"
        assert new_file.exists()

    def test_rename_source_not_found(self, handler):
        """测试重命名不存在的文件"""
        result = handler.execute(
            command="rename",
            old_path="/memories/nonexistent.txt",
            new_path="/memories/new.txt"
        )
        
        assert "error" in result
        assert "Source path not found" in result["error"]

    def test_rename_destination_exists(self, handler):
        """测试重命名到已存在的路径"""
        # 创建两个文件
        old_file = handler.memory_root / "old.txt"
        old_file.write_text("old")
        
        new_file = handler.memory_root / "new.txt"
        new_file.write_text("new")
        
        result = handler.execute(
            command="rename",
            old_path="/memories/old.txt",
            new_path="/memories/new.txt"
        )
        
        assert "error" in result
        assert "Destination already exists" in result["error"]

    def test_clear_all_memory(self, handler):
        """测试清空所有记忆"""
        # 创建一些文件
        (handler.memory_root / "file1.txt").write_text("content1")
        (handler.memory_root / "file2.txt").write_text("content2")
        
        result = handler.clear_all_memory()
        
        assert "success" in result
        assert handler.memory_root.exists()
        
        # 验证目录已清空
        items = list(handler.memory_root.iterdir())
        assert len(items) == 0
