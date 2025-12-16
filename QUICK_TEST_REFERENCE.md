# 快速测试参考

## 📋 概览

本项目对 **prompts-library** (提示词库转换工具) 进行了全面的功能测试。

- **测试文件**: `libs/external/prompts-library/test_all_methods.py`
- **总测试数**: 19个
- **通过率**: 100% (19/19)
- **执行时间**: ~1秒

---

## 🚀 快速运行

```bash
cd /home/engine/project/libs/external/prompts-library
python3 test_all_methods.py
```

**预期输出** (最后3行):
```
总计:  19 个测试
通过:  19 个 (100%)
失败:  0 个
```

---

## 📊 测试分类

### main.py - 控制器 (9个测试)
| 测试 | 功能 | 状态 |
|-----|------|------|
| get_repo_root | 获取仓库根目录 | ✓ |
| list_excel_files | 列举Excel文件 | ✓ |
| list_excel_files_empty_dir | 处理空目录 | ✓ |
| has_prompt_files | 检测提示词文件 | ✓ |
| has_prompt_files_no_match | 排除非提示词 | ✓ |
| list_doc_sets | 列举文档集 | ✓ |
| build_candidates | 构建候选项 | ✓ |
| parse_args_defaults | 默认参数 | ✓ |
| parse_args_with_select | 自定义参数 | ✓ |

### start_convert.py - 启动器 (4个测试)
| 测试 | 功能 | 状态 |
|-----|------|------|
| ts_from_path | 时间戳生成 | ✓ |
| find_xlsx_files | 查找Excel | ✓ |
| has_prompt_files | 检测提示词 | ✓ |
| load_module_dynamic | 动态加载模块 | ✓ |

### convert_local.py - 转换引擎 (3个测试)
| 测试 | 功能 | 状态 |
|-----|------|------|
| ExcelPromptConverter_init | 初始化转换器 | ✓ |
| sanitize_filename | 清理文件名 | ✓ |
| load_config_missing | 缺失配置处理 | ✓ |

### 集成测试 (3个测试)
| 测试 | 功能 | 状态 |
|-----|------|------|
| candidate_selection_flow | 端到端流程 | ✓ |
| excel_path_resolution | 路径解析 | ✓ |
| nested_docs_detection | 嵌套目录检测 | ✓ |

---

## 🔑 关键方法验证

### 1️⃣ 文件发现
```python
# 列举Excel文件
list_excel_files(excel_dir: Path) -> List[Path]

# 检测提示词文件（模式：(r,c)_*.md）
has_prompt_files(directory: Path) -> bool

# 列举文档集
list_doc_sets(docs_dir: Path) -> List[Path]
```

### 2️⃣ 时间戳生成
```python
# 格式: YYYY_MMDD_HHMMSS
ts_from_path(p: Path) -> str
# 示例: "2025_1216_140019" (16个字符)
```

### 3️⃣ 转换器初始化
```python
converter = ExcelPromptConverter(
    project_root: Path,
    prompt_library_dir: Path,
    excel_path: Path,
    category_name: str = "prompt-category",
    config_path: Optional[Path] = None,
    output_root: Optional[Path] = None,
)
```

### 4️⃣ 文件名清理
```python
_sanitize_filename("Hello/World:Invalid|Chars")
# 返回: "HelloWorldInvalidChars"
```

---

## 📈 测试覆盖范围

✓ **单元测试**: 16个  
✓ **集成测试**: 3个  
✓ **边界情况**: 充分覆盖  
✓ **错误处理**: 已验证  

---

## 📂 关键文件位置

| 文件 | 位置 | 大小 |
|-----|-----|------|
| 测试代码 | `libs/external/prompts-library/test_all_methods.py` | 600行 |
| 详细报告 | `COMPLEX_EXAMPLE_TEST_REPORT.md` | 570行 |
| 执行指南 | `TEST_EXECUTION_GUIDE.md` | 400行 |
| 主程序 | `libs/external/prompts-library/main.py` | 275行 |
| 启动器 | `libs/external/prompts-library/scripts/start_convert.py` | 189行 |
| 转换引擎 | `libs/external/prompts-library/scripts/convert_local.py` | 550行 |

---

## 🎯 测试场景

### 场景1: Excel转Markdown
```
Excel → 解析 → 生成Markdown文件集 → 输出到snapshot目录
```

### 场景2: 文档发现
```
扫描目录 → 检测(r,c)_*.md文件 → 构建候选项列表
```

### 场景3: 时间戳追踪
```
获取文件mtime → 格式化为YYYY_MMDD_HHMMSS → 作为输出目录名
```

---

## 🔧 依赖

```
rich           # 终端美化
InquirerPy     # 交互式选择
pandas         # 数据处理
openpyxl       # Excel读写
PyYAML         # 配置解析
python-dotenv  # 环境变量
```

---

## ✅ 验证清单

- [x] 19个测试全部通过
- [x] 所有关键方法已测试
- [x] 边界情况已覆盖
- [x] 集成测试已验证
- [x] 详细文档已生成
- [x] 执行指南已完成
- [x] 时间戳格式正确
- [x] 路径解析工作正常
- [x] 文件检测准确
- [x] 模块加载成功

---

## 📚 详细文档

想了解更多? 请参考:

1. **COMPLEX_EXAMPLE_TEST_REPORT.md** - 完整的测试报告
   - 系统架构描述
   - 每个测试的详细说明
   - 性能指标
   - 改进建议

2. **TEST_EXECUTION_GUIDE.md** - 执行指南
   - 环境准备
   - 详细的测试步骤
   - 常见问题解答
   - 扩展测试建议

3. **test_all_methods.py** - 测试源代码
   - 完整的测试实现
   - 可运行的代码示例
   - 隔离的测试环境

---

## 🎓 学习资源

### 了解prompts-library

主要组件:
1. **main.py** - 交互式控制器
2. **start_convert.py** - 非交互式启动器  
3. **convert_local.py** - Excel解析和转换引擎
4. **excel_to_docs.py** / **docs_to_excel.py** - 双向转换适配器

### 关键概念

- **时间戳格式**: `YYYY_MMDD_HHMMSS` (16字符)
- **提示词检测**: `(行,列)_描述.md` 模式
- **候选项**: 可转换的Excel或Markdown源
- **快照输出**: 非破坏性的output_root参数

---

## 💡 提示

### 如何添加新测试

1. 在相应的TestXxx类中添加新方法
2. 方法名必须以`test_`开头
3. 使用`assert`验证结果
4. 返回描述性字符串作为结果信息

### 如何调试失败的测试

```bash
# 运行并输出详细信息
python3 -u test_all_methods.py 2>&1 | tee debug.log

# 检查具体的错误信息
grep -A5 "FAIL\|ERROR" debug.log
```

---

## 📞 联系信息

- **项目**: Vibe Coding CN
- **模块**: prompts-library
- **测试日期**: 2025-12-16
- **测试环境**: Python 3.12.3

---

**🎉 所有测试通过！系统准备就绪。**
