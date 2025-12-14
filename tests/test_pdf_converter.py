#!/usr/bin/env python3
"""
测试PDF转换工具的所有方法
"""
import pytest
from pathlib import Path
import sys
import zipfile
import os
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent.parent / "libs" / "external" / "XHS-image-to-PDF-conversion"))

from pdf import 自然排序键, zip转pdf


class Test自然排序键:
    """测试自然排序键函数"""

    def test_numeric_sorting(self):
        """测试数字排序"""
        files = ["file10.jpg", "file2.jpg", "file1.jpg", "file20.jpg"]
        sorted_files = sorted(files, key=自然排序键)
        
        assert sorted_files == ["file1.jpg", "file2.jpg", "file10.jpg", "file20.jpg"]

    def test_mixed_sorting(self):
        """测试混合文本和数字排序"""
        files = ["a10b5.jpg", "a2b10.jpg", "a2b2.jpg"]
        sorted_files = sorted(files, key=自然排序键)
        
        assert sorted_files == ["a2b2.jpg", "a2b10.jpg", "a10b5.jpg"]

    def test_alphabetic_sorting(self):
        """测试纯字母排序"""
        files = ["zebra.jpg", "apple.jpg", "banana.jpg"]
        sorted_files = sorted(files, key=自然排序键)
        
        assert sorted_files == ["apple.jpg", "banana.jpg", "zebra.jpg"]

    def test_case_insensitive(self):
        """测试大小写不敏感排序"""
        files = ["File1.jpg", "file2.jpg", "FILE3.jpg"]
        sorted_files = sorted(files, key=自然排序键)
        
        # 应该按照数字排序，大小写不影响
        assert sorted_files[0].lower() == "file1.jpg"
        assert sorted_files[1].lower() == "file2.jpg"
        assert sorted_files[2].lower() == "file3.jpg"


class TestZip转PDF:
    """测试zip转pdf函数"""

    @pytest.fixture
    def create_test_images(self, tmp_path):
        """创建测试图片文件"""
        def _create_images(num_images=3):
            images = []
            for i in range(1, num_images + 1):
                img_path = tmp_path / f"image{i}.jpg"
                # 创建简单的测试图片
                img = Image.new('RGB', (100, 100), color=(255, 0, 0))
                img.save(img_path)
                images.append(img_path)
            return images
        return _create_images

    @pytest.fixture
    def create_test_zip(self, tmp_path, create_test_images):
        """创建测试ZIP文件"""
        def _create_zip(num_images=3, zip_name="test.zip"):
            images = create_test_images(num_images)
            zip_path = tmp_path / zip_name
            
            with zipfile.ZipFile(zip_path, 'w') as zf:
                for img in images:
                    zf.write(img, img.name)
            
            # 删除原始图片文件
            for img in images:
                img.unlink()
            
            return zip_path
        return _create_zip

    def test_zip转pdf_success(self, tmp_path, create_test_zip):
        """测试成功转换ZIP到PDF"""
        zip_path = create_test_zip(3, "test.zip")
        
        result = zip转pdf(str(zip_path))
        
        assert result is not None
        
        # 验证PDF文件已创建
        pdf_path = tmp_path / "test.pdf"
        assert pdf_path.exists()
        
        # 验证ZIP文件已删除
        assert not zip_path.exists()

    def test_zip转pdf_with_sorted_images(self, tmp_path):
        """测试图片按自然顺序排序"""
        # 创建乱序命名的图片
        img_names = ["image10.jpg", "image2.jpg", "image1.jpg"]
        images = []
        
        for name in img_names:
            img_path = tmp_path / name
            img = Image.new('RGB', (100, 100), color=(255, 0, 0))
            img.save(img_path)
            images.append(img_path)
        
        # 创建ZIP文件
        zip_path = tmp_path / "sorted_test.zip"
        with zipfile.ZipFile(zip_path, 'w') as zf:
            for img in images:
                zf.write(img, img.name)
        
        # 清理原始图片
        for img in images:
            img.unlink()
        
        result = zip转pdf(str(zip_path))
        
        assert result is not None
        pdf_path = tmp_path / "sorted_test.pdf"
        assert pdf_path.exists()

    def test_zip转pdf_multiple_formats(self, tmp_path):
        """测试支持多种图片格式"""
        # 创建不同格式的图片
        formats = [
            ("image1.jpg", "JPEG"),
            ("image2.png", "PNG"),
            ("image3.bmp", "BMP"),
        ]
        
        for filename, fmt in formats:
            img_path = tmp_path / filename
            img = Image.new('RGB', (100, 100), color=(255, 0, 0))
            img.save(img_path, format=fmt)
        
        # 创建ZIP文件
        zip_path = tmp_path / "multi_format.zip"
        with zipfile.ZipFile(zip_path, 'w') as zf:
            for filename, _ in formats:
                zf.write(tmp_path / filename, filename)
        
        # 清理原始图片
        for filename, _ in formats:
            (tmp_path / filename).unlink()
        
        result = zip转pdf(str(zip_path))
        
        assert result is not None
        pdf_path = tmp_path / "multi_format.pdf"
        assert pdf_path.exists()

    def test_zip转pdf_empty_zip(self, tmp_path):
        """测试空ZIP文件"""
        zip_path = tmp_path / "empty.zip"
        
        # 创建空ZIP文件
        with zipfile.ZipFile(zip_path, 'w') as zf:
            pass
        
        result = zip转pdf(str(zip_path))
        
        assert result is None

    def test_zip转pdf_no_images(self, tmp_path):
        """测试不包含图片的ZIP文件"""
        zip_path = tmp_path / "no_images.zip"
        
        # 创建只包含文本文件的ZIP
        text_file = tmp_path / "text.txt"
        text_file.write_text("This is text")
        
        with zipfile.ZipFile(zip_path, 'w') as zf:
            zf.write(text_file, text_file.name)
        
        text_file.unlink()
        
        result = zip转pdf(str(zip_path))
        
        assert result is None

    def test_zip转pdf_invalid_zip(self, tmp_path):
        """测试无效的ZIP文件"""
        # 创建一个非ZIP文件
        invalid_zip = tmp_path / "invalid.zip"
        invalid_zip.write_text("This is not a zip file")
        
        result = zip转pdf(str(invalid_zip))
        
        assert result is None

    def test_zip转pdf_rgba_to_rgb_conversion(self, tmp_path):
        """测试RGBA到RGB的转换"""
        # 创建RGBA格式的PNG图片
        img_path = tmp_path / "rgba_image.png"
        img = Image.new('RGBA', (100, 100), color=(255, 0, 0, 128))
        img.save(img_path, format='PNG')
        
        # 创建ZIP文件
        zip_path = tmp_path / "rgba_test.zip"
        with zipfile.ZipFile(zip_path, 'w') as zf:
            zf.write(img_path, img_path.name)
        
        img_path.unlink()
        
        result = zip转pdf(str(zip_path))
        
        assert result is not None
        pdf_path = tmp_path / "rgba_test.pdf"
        assert pdf_path.exists()

    def test_zip转pdf_nested_directories(self, tmp_path):
        """测试嵌套目录中的图片"""
        # 创建嵌套目录结构
        subdir = tmp_path / "subdir"
        subdir.mkdir()
        
        img_path = subdir / "image.jpg"
        img = Image.new('RGB', (100, 100), color=(255, 0, 0))
        img.save(img_path)
        
        # 创建ZIP文件
        zip_path = tmp_path / "nested.zip"
        with zipfile.ZipFile(zip_path, 'w') as zf:
            zf.write(img_path, f"subdir/{img_path.name}")
        
        img_path.unlink()
        subdir.rmdir()
        
        result = zip转pdf(str(zip_path))
        
        assert result is not None
        pdf_path = tmp_path / "nested.pdf"
        assert pdf_path.exists()
