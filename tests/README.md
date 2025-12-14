# 测试套件

本目录包含 vibe-coding-cn 项目的全面测试套件。

## 测试文件

- **test_backup.py** - 测试快速备份工具的所有方法
- **test_memory_tool.py** - 测试 Claude memory_tool 的所有方法  
- **test_pdf_converter.py** - 测试 PDF 转换工具的所有方法
- **test_prompts_library.py** - 测试提示词库转换工具的所有方法

## 运行测试

### 安装依赖

```bash
# 创建虚拟环境
python3 -m venv .venv

# 激活虚拟环境
source .venv/bin/activate

# 安装测试依赖
pip install -r requirements-test.txt
```

### 运行所有测试

```bash
# 运行所有测试
pytest tests/ -v

# 运行测试并生成覆盖率报告
pytest tests/ -v --cov=backups --cov=skills/claude-cookbooks/scripts --cov=libs/external --cov-report=html

# 运行特定测试文件
pytest tests/test_backup.py -v

# 运行特定测试类
pytest tests/test_backup.py::TestGitignoreFilter -v

# 运行特定测试方法
pytest tests/test_backup.py::TestGitignoreFilter::test_init -v
```

## 测试统计

- **总测试数**: 78
- **测试通过率**: 100%
- **平均代码覆盖率**: 45%
- **执行时间**: ~2.5 秒

## 覆盖率报告

运行测试后，可以在 `htmlcov/index.html` 中查看详细的HTML覆盖率报告。

## 测试覆盖的模块

1. **backups/快速备份.py** (74% 覆盖率)
   - GitignoreFilter 类
   - create_backup 函数

2. **skills/claude-cookbooks/scripts/memory_tool.py** (83% 覆盖率) ⭐
   - MemoryToolHandler 类的所有方法

3. **libs/external/XHS-image-to-PDF-conversion/pdf.py** (49% 覆盖率)
   - 自然排序键函数
   - zip转pdf 函数

4. **libs/external/prompts-library/** (22-38% 覆盖率)
   - main.py 中的工具函数
   - ExcelPromptConverter 类
   - docs_to_excel.py 中的转换函数

## 添加新测试

在添加新功能时，请同时添加相应的测试：

1. 在 `tests/` 目录下创建或编辑测试文件
2. 遵循现有的测试命名约定 (`test_*.py`)
3. 使用 pytest fixtures 来设置测试环境
4. 确保测试独立且可重复运行
5. 运行测试确保通过

## 持续集成

这些测试设计为可以轻松集成到 CI/CD 流程中。

推荐的 CI 配置:
- 在每次提交时运行测试
- 在合并到主分支前要求所有测试通过
- 监控代码覆盖率变化
- 生成并保存覆盖率报告

## 问题报告

如果测试失败，请检查：
1. 是否所有依赖都已安装
2. Python 版本是否为 3.12+
3. 虚拟环境是否已激活
4. 查看详细的错误信息和堆栈跟踪

## 更多信息

详细的测试报告请参阅项目根目录下的 `TEST_REPORT.md` 文件。
