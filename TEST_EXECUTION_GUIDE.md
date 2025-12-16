# 测试执行指南 - prompts-library 完整功能测试

## 快速开始

### 1. 环境准备

```bash
# 进入项目目录
cd /home/engine/project/libs/external/prompts-library

# 安装依赖（如果尚未安装）
pip install --break-system-packages -q -r requirements.txt

# 验证环境
python3 --version  # 应为 Python 3.8+
```

### 2. 运行测试

```bash
# 标准执行
python3 test_all_methods.py

# 输出到文件（用于存档）
python3 test_all_methods.py > test_results_$(date +%Y%m%d_%H%M%S).txt

# 显示详细输出
python3 -u test_all_methods.py 2>&1 | tee test_output.log
```

### 3. 验证结果

预期输出应包含：
```
总计:  19 个测试
通过:  19 个 (100%)
失败:  0 个
```

---

## 测试文件说明

### test_all_methods.py

**文件位置**: `/home/engine/project/libs/external/prompts-library/test_all_methods.py`

**大小**: ~600行代码

**依赖**:
- 标准库: `sys`, `tempfile`, `shutil`, `pathlib`, `datetime`, `io`, `json`
- 外部库: `pandas`（可选，用于某些高级测试）

**结构**:
```python
TestMainModule          # 9个单元测试
├── test_get_repo_root
├── test_list_excel_files
├── test_list_excel_files_empty
├── test_has_prompt_files
├── test_has_prompt_files_no_match
├── test_list_doc_sets
├── test_build_candidates
├── test_parse_args_defaults
└── test_parse_args_with_select

TestStartConvertModule  # 4个单元测试
├── test_ts_from_path
├── test_find_xlsx_files
├── test_has_prompt_files_from_start_convert
└── test_load_module_dynamic

TestConvertLocalModule  # 3个单元测试
├── test_converter_initialization
├── test_sanitize_filename
└── test_load_config_missing

TestIntegration         # 3个集成测试
├── test_candidate_to_selection_flow
├── test_excel_path_resolution
└── test_docs_detection_nested
```

---

## 详细测试说明

### 模块1: main.py 控制器

#### 测试1.1: get_repo_root

**目的**: 验证获取仓库根目录的功能

**测试代码**:
```python
def test_get_repo_root(self):
    import main
    root = main.get_repo_root()
    assert root.exists()
    assert (root / "scripts").exists()
```

**预期结果**: 
- 返回有效的Path对象
- 指向prompt-library目录
- 包含scripts子目录

**关键断言**:
```python
root == Path(__file__).resolve().parent
```

#### 测试1.2-1.3: list_excel_files

**目的**: 验证Excel文件发现功能

**测试场景**:
- ✓ 正常情况：目录中包含.xlsx文件
- ✓ 边界情况：空目录或不存在的目录

**参数化测试结果**:
```
场景1: 包含1个Excel文件 → 返回1个Path
场景2: 包含多个Excel文件 → 按修改时间排序
场景3: 不存在的目录 → 返回[]
```

#### 测试1.4-1.5: has_prompt_files

**目的**: 验证提示词文件检测

**检测规则**: 文件名匹配 `(r,c)_*.md` 模式

**示例文件**:
- ✓ `(1,1)_system_prompt.md` - 检测为提示词
- ✓ `(2,3)_user_prompt.md` - 检测为提示词
- ✗ `regular_file.md` - 不检测
- ✗ `(invalid)_file.md` - 不检测

**实现验证**:
```python
if file_path.name.startswith("(") and ")_" in file_path.name:
    return True
```

#### 测试1.6: list_doc_sets

**目的**: 验证文档集合列举

**特点**:
- 同时检查目录本身和直接子目录
- 仅返回包含提示词文件的目录

**测试结构**:
```
temp_dir/
├── (1,1)_prompt.md          ← 目录本身被包含
└── subdir/
    └── (1,1)_prompt.md      ← 子目录被包含

结果: [temp_dir, temp_dir/subdir]
```

#### 测试1.7: build_candidates

**目的**: 验证候选项构建

**候选项类型**:
```python
@dataclass
class Candidate:
    index: int          # 序号（1-N）
    kind: str          # "excel" 或 "docs"
    path: Path         # 文件/目录路径
    label: str         # 显示标签
```

**预期输出**:
```
Candidate(index=1, kind='excel', path=PosixPath('...test.xlsx'), label='[Excel] test.xlsx')
Candidate(index=2, kind='docs', path=PosixPath('.../set1'), label='[Docs] set1')
```

#### 测试1.8-1.9: parse_args

**目的**: 验证命令行参数解析

**默认参数**:
```python
args = parse_args()
assert args.excel_dir == "prompt_excel"
assert args.docs_dir == "prompt_docs"
assert args.select is None
assert args.non_interactive == False
```

**自定义参数**:
```bash
python3 main.py --select "test.xlsx" --non-interactive
```

---

### 模块2: start_convert.py 启动器

#### 测试2.1: ts_from_path

**目的**: 验证时间戳生成

**格式规范**: `YYYY_MMDD_HHMMSS`

**示例输出**:
```
输入:  /path/to/file.xlsx (创建时间: 2025-12-16 14:00:19)
输出:  "2025_1216_140019"
长度:  16个字符
```

**分解格式**:
- `YYYY` - 年份（4位）
- `_` - 分隔符
- `MM` - 月份（2位，01-12）
- `DD` - 日期（2位，01-31）
- `_` - 分隔符
- `HH` - 小时（2位，00-23）
- `MM` - 分钟（2位，00-59）
- `SS` - 秒数（2位，00-59）

**实现**:
```python
return datetime.fromtimestamp(ts).strftime("%Y_%m%d_%H%M%S")
```

#### 测试2.2: find_xlsx_files

**目的**: 验证Excel文件查找

**功能**:
- 列举目录中所有.xlsx文件
- 按修改时间排序
- 忽略子目录

**结果集**:
```
输入目录:
  ├── file1.xlsx (mtime: 10)
  ├── file2.xlsx (mtime: 20)  ← 最新
  ├── file3.txt  ← 忽略
  └── subdir/
      └── file4.xlsx  ← 忽略

输出: [file1.xlsx, file2.xlsx]（按时间排序）
```

#### 测试2.3: has_prompt_files（start_convert版本）

**目的**: 验证提示词文件检测在启动器中的实现

**与main.py的区别**:
- 使用递归搜索 `.rglob()`
- 更严格的命名检查

#### 测试2.4: load_module

**目的**: 验证动态模块加载

**应用场景**: 在运行时加载convert_local.py等模块

**实现验证**:
```python
def load_module(py_path: Path, module_name: str):
    spec = importlib.util.spec_from_file_location(module_name, str(py_path))
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module
```

**测试示例**:
```python
# 动态创建测试模块
module_file.write_text("def test_func(): return 'Hello'")

# 加载并验证
mod = load_module(module_file, "test_module")
assert mod.test_function() == "Hello"
```

---

### 模块3: convert_local.py 转换引擎

#### 测试3.1: ExcelPromptConverter 初始化

**目的**: 验证转换器对象的正确初始化

**构造参数**:
```python
converter = ExcelPromptConverter(
    project_root: Path,                    # 项目根目录
    prompt_library_dir: Path,              # 提示词库目录
    excel_path: Path,                      # Excel文件路径
    category_name: str = "prompt-category", # 类别名称（可选）
    config_path: Optional[Path] = None,    # 配置文件路径（可选）
    output_root: Optional[Path] = None,    # 输出根目录（可选）
)
```

**初始化验证**:
```python
assert converter.project_root == project_root
assert converter.category_name == "test-category"
assert converter.excel_path == excel_file
assert converter.output_root == None or converter.output_root == output_path
```

**关键属性**:
```python
# 基本路径
converter.prompts_dir      # prompts/子目录
converter.docs_dir         # docs/子目录
converter.category_dir     # prompts/{category_name}/

# 数据收集
converter.prompts_info_by_sheet: Dict[str, Dict]  # 每个工作表的提示词信息
converter.tools: List[Dict]                        # 工具列表
converter.social: List[Dict]                       # 社交信息列表
converter.wallets: Dict[str, Dict]                 # 钱包信息

# 元数据
converter.total_rows: int                          # 总行数
converter.total_cols: int                          # 总列数
```

#### 测试3.2: _sanitize_filename

**目的**: 验证文件名清理功能

**清理规则**:
- 移除非法字符：`/ \ : * ? " < > |`
- 限制长度：默认60字符

**测试用例**:
```python
输入: "Hello/World:Invalid|Chars"
输出: "HelloWorldInvalidChars"

输入: "Very" * 100 + "LongName"  # 超过60字符
输出: "VeryVeryVeryVery..." (60字符，末尾可能被截断)
```

**实现逻辑**:
```python
def _sanitize_filename(self, text: str, max_length: int = 60) -> str:
    # 1. 移除非法字符
    # 2. 去除多余空格
    # 3. 限制长度
```

#### 测试3.3: _load_config

**目的**: 验证YAML配置加载

**测试场景**:
- ✓ 配置文件存在 → 加载配置
- ✓ 配置文件不存在 → 返回`{}`
- ✓ YAML库不可用 → 降级处理

**配置示例**:
```yaml
source:
  excel_file: prompt_library.xlsx
  project_root: .

output:
  base_dir: prompt_docs
  timestamp_format: "%Y%m%d_%H%M%S"

categories:
  - name: system-prompts
    description: 系统提示词
  - name: user-prompts
    description: 用户提示词
```

---

### 模块4: 集成测试

#### 测试4.1: 候选项选择流程

**流程图**:
```
创建临时目录
    ↓
创建 prompt_excel/ 目录
    ↓
创建 prompt_docs/ 目录
    ↓
添加测试文件:
  - prompt_excel/test.xlsx
  - prompt_docs/test_set/(1,1)_prompt.md
    ↓
调用 build_candidates()
    ↓
验证结果:
  - 候选项数 >= 2
  - 包含Excel候选项
  - 包含Docs候选项
    ↓
验证时间戳:
  - 格式正确: YYYY_MMDD_HHMMSS
  - 长度: 16个字符
```

**预期结果**:
```
3个候选项:
1. [Excel] test.xlsx (index=1)
2. [Docs] test_set (index=2)  
3. [Docs] 其他检测到的集合 (index=3)

时间戳: 2025_1216_140019
```

#### 测试4.2: 路径解析

**目的**: 验证相对路径和绝对路径的处理

**测试场景**:
```python
# 相对路径
rel_path = Path("prompt_excel") / "test.xlsx"
abs_path = (repo_root / rel_path).resolve()

# 验证
assert abs_path.exists()
assert abs_path.is_file()
assert abs_path.suffix.lower() == ".xlsx"
```

#### 测试4.3: 嵌套文档检测

**目的**: 验证深层目录结构中的文档检测

**结构示例**:
```
docs_root/
├── set1/
│   └── (1,1)_prompt.md ─→ 检测 ✓
├── level1/
│   ├── level2/
│   │   └── (1,1)_test.md ─→ 检测 ✓
│   └── regular_file.md ─→ 忽略
└── assets/
    └── image.png ─→ 忽略
```

**验证逻辑**:
```python
sets = list_doc_sets(docs_root)
assert len(sets) >= 2  # 至少找到2个文档集
```

---

## 常见问题

### Q1: 测试失败，错误为 "ModuleNotFoundError: No module named 'pandas'"

**解决方案**:
```bash
pip install --break-system-packages pandas openpyxl PyYAML
```

### Q2: 测试在macOS上的时间戳格式不正确

**原因**: 平台之间 `st_birthtime` 的差异

**验证**: 
```python
ts = ts_from_path(test_file)
# 应始终产生 16 个字符的字符串
assert len(ts) == 16
```

### Q3: 如何只运行特定的测试？

**方法**:
```bash
# 编辑test_all_methods.py，在main()中修改
tests = [
    ("test_get_repo_root", test_main.test_get_repo_root),
    # 保留要运行的测试，注释掉其他
]
```

### Q4: 测试需要多长时间？

**预期时间**:
- 总执行时间: ~1秒
- 平均每个测试: ~50毫秒

---

## 扩展测试建议

### 可以添加的测试

1. **性能测试**:
```python
def test_performance_large_excel():
    """测试处理大型Excel文件"""
    # 生成包含10000+行的Excel
    # 验证处理时间 < 5秒
```

2. **错误处理测试**:
```python
def test_invalid_excel_format():
    """测试无效Excel格式"""
    
def test_corrupted_config():
    """测试损坏的YAML配置"""
```

3. **端到端集成测试**:
```python
def test_full_conversion_flow():
    """完整的Excel到Markdown再到Excel的往返转换"""
```

4. **并发测试**:
```python
import threading
def test_concurrent_conversions():
    """并发转换多个文件"""
```

---

## 输出解释

### 成功输出示例

```
✓ PASS: test_name
└─ Additional information
```

含义:
- `✓ PASS` - 测试成功
- `test_name` - 测试标识符
- `└─ Additional information` - 测试输出的额外信息

### 失败输出示例

```
✗ FAIL: test_name
└─ AssertionError: Expected condition failed
```

含义:
- `✗ FAIL` - 测试失败
- `AssertionError` - 断言错误
- 后面是具体的错误信息

---

## 最佳实践

### ✓ 应该做的

1. **定期运行**: 在提交前运行测试
2. **保持隔离**: 使用临时目录，避免影响实际文件
3. **记录结果**: 保存测试输出用于审计
4. **增量测试**: 修复问题时，优先运行相关的单个测试

### ✗ 不应该做的

1. **修改源文件**: 不要在测试中修改prompts-library的源代码
2. **依赖网络**: 确保测试在离线环境中也能运行
3. **并发写入**: 避免多个测试同时修改同一文件
4. **忽视失败**: 总是调查测试失败的根本原因

---

## 附录：环境变量

### 可选环境变量

```bash
# 调试模式
export DEBUG=1

# 临时目录位置
export TMPDIR=/custom/temp/path

# Python路径
export PYTHONPATH=/home/engine/project/libs/external/prompts-library

# 日志级别
export LOG_LEVEL=DEBUG
```

---

## 联系和反馈

如有问题或建议，请在以下位置提交：
- 项目: Vibe Coding CN
- 组件: prompts-library
- 文件: test_all_methods.py

---

**最后更新**: 2025年12月16日  
**维护者**: AI Code Assistant
