# 算术练习系统 - 开发文档

## 1. 项目概述

### 1.1 项目简介

算术练习系统是一个面向小学教育的教学辅助工具，支持老师布置作业、学生完成练习、自动/手动批改等功能。系统采用模块化设计，具有良好的扩展性和维护性。

### 1.2 系统特点

- 支持老师和学生两种角色模式
- 提供自动检测模式智能提示
- 支持加减法混合运算题目生成
- 提供手动和自动两种批改方式
- 支持作业截止时间管理
- 数据持久化存储（JSON 格式）

---

## 2. 系统架构

### 2.1 项目结构

```
arithmetic_practice_system/
├── main.py                    # 主程序入口
├── managers/                  # 管理器模块
│   ├── __init__.py
│   ├── problem_manager.py     # 题目管理器
│   └── homework_manager.py    # 作业管理器
├── generators/               # 生成器模块
│   ├── __init__.py
│   └── problem_generator.py  # 题目生成器
├── validators/               # 验证器模块
│   ├── __init__.py
│   └── problem_validator.py  # 题目验证器
├── models/                   # 数据模型
│   ├── __init__.py
│   ├── binary_operation.py   # 二元运算类
│   └── exercise.py          # 习题类
├── grading/                  # 批改模块
│   ├── __init__.py
│   └── auto_grader.py       # 自动批改器
├── modes/                    # 模式模块
│   ├── __init__.py
│   ├── teacher_mode.py      # 老师模式
│   ├── student_mode.py      # 学生模式
│   └── auto_detect_mode.py  # 自动检测模式
├── utils/                    # 工具模块
│   ├── __init__.py
│   ├── input_utils.py       # 输入工具
│   └── display_utils.py     # 显示工具
└── data/                    # 数据文件（运行时生成）
    ├── homework.json        # 作业数据
    ├── answers.json         # 答案数据
    └── grades.json          # 成绩数据
```

---

## 3. 核心模块详解

### 3.1 数据模型模块 (models)

#### 3.1.1 抽象类：BinaryOperation

**文件位置**: `models/binary_operation.py`

**功能说明**:
定义二元运算的抽象基类，提供统一的运算接口。

**类结构**:

```python
class BinaryOperation(ABC):
    # 抽象方法
    @abstractmethod
    def calculate(self)          # 执行计算
    @abstractmethod
    def get_symbol(self)         # 获取运算符符号

    # 具体方法
    def __init__(self, left_operand, right_operand)  # 初始化操作数
    def __str__(self)            # 转换为字符串表示
```

**派生类**:

1. **AdditionOperation** (加法运算类)

   - 实现 `calculate()`: 返回 `left_operand + right_operand`
   - 实现 `get_symbol()`: 返回 "+"

2. **SubtractionOperation** (减法运算类)
   - 实现 `calculate()`: 返回 `left_operand - right_operand`
   - 实现 `get_symbol()`: 返回 "-"

#### 3.1.2 习题类：Exercise

**文件位置**: `models/exercise.py`

**功能说明**:
管理题目集合的基础类。

**类结构**:

```python
class Exercise:
    # 方法
    __init__(problems=None)      # 初始化习题集
    add_problem(operation)       # 添加题目
    remove_problem(index)        # 删除题目
    get_problem(index)           # 获取题目
    get_problems_count()         # 获取题目数量
    __str__()                    # 转换为字符串
```

**派生类**:

1. **ArithmeticExercise** (算术习题类)
   - 扩展方法:
     - `generate_mixed_problems(count)`: 生成混合运算题目
     - `to_string_list(with_answers=True)`: 转换为字符串列表

### 3.2 管理器模块 (managers)

#### 3.2.1 ProblemManager (题目管理器)

**文件位置**: `managers/problem_manager.py`

**功能说明**:
管理已生成题目的唯一性，避免重复。

**类结构**:

```python
class ProblemManager:
    # 属性
    generated_problems: set      # 已生成题目集合

    # 方法
    is_duplicate(problem)        # 检查是否重复
    add_problem(problem)         # 添加题目
    clear_history()              # 清空历史记录
    get_unique_problem_count()   # 获取唯一题目数量
```

#### 3.2.2 HomeworkManager (作业管理器)

**文件位置**: `managers/homework_manager.py`

**功能说明**:
管理作业的创建、存储、加载和批改功能。

**核心功能**:

1. **作业管理**

   - `save_homework(problems, homework_id, deadline)`: 保存作业
   - `load_homework(homework_id)`: 加载特定作业
   - `update_homework_deadline()`: 更新截止时间
   - `delete_homework()`: 删除作业

2. **答案管理**

   - `save_answers()`: 保存学生答案
   - `load_ungraded_answers()`: 加载未批改答案

3. **成绩管理**
   - `save_grade()`: 保存批改成绩
   - `load_student_grades()`: 加载学生成绩

**数据文件**:

- `homework.json`: 存储作业信息
- `answers.json`: 存储学生答案
- `grades.json`: 存储批改成绩

### 3.3 生成器模块 (generators)

#### 3.3.1 题目生成函数

**文件位置**: `generators/problem_generator.py`

**功能函数**:

1. **generate_addition_problems(num_problems)**

   - 生成指定数量的不重复加法题目
   - 操作数范围: 0-100
   - 和不超过 100
   - 内置去重机制

2. **generate_subtraction_problems(num_problems)**

   - 生成指定数量的不重复减法题目
   - 被减数范围: 0-100
   - 减数不超过被减数
   - 内置去重机制

3. **generate_mixed_problems(num_problems=50)**
   - 生成混合加减法题目
   - 调用 ArithmeticExercise 的生成方法

### 3.4 验证器模块 (validators)

#### 3.4.1 题目验证函数

**文件位置**: `validators/problem_validator.py`

**功能函数**:

1. **validate_single_problem(problem)**

   - 验证单个题目格式
   - 检查操作数范围
   - 验证计算结果
   - 返回: (是否有效, 错误信息)

2. **validate_problems(problems)**
   - 批量验证题目列表
   - 返回: (有效题目列表, 无效题目列表及原因)

### 3.5 批改模块 (grading)

#### 3.5.1 自动批改器

**文件位置**: `grading/auto_grader.py`

**功能函数**:

- **auto_grade_answers(homework_problems, student_answers)**
  - 自动对比学生答案与正确答案
  - 计算得分和正确率
  - 生成详细批改记录
  - 支持"未作答"情况处理

### 3.6 模式模块 (modes)

#### 3.6.1 TeacherMode (老师模式)

**文件位置**: `modes/teacher_mode.py`

**功能菜单**:

1. **创建新作业**

   - 支持手动输入和自动生成
   - 支持设置截止时间
   - 题目验证和去重

2. **批改作业**

   - 手动批改: 逐题判断正确性
   - 自动批改: 自动计算得分
   - 支持重新批改

3. **作业管理**

   - 修改截止时间
   - 修改题目内容
   - 删除作业

4. **成绩管理**
   - 查看所有成绩
   - 重新批改作业
   - 删除成绩记录

#### 3.6.2 StudentMode (学生模式)

**文件位置**: `modes/student_mode.py`

**功能菜单**:

1. **完成老师布置的作业**

   - 选择可用作业
   - 查看题目（不带答案）
   - 提交答案（检查截止时间）

2. **自主练习**

   - 自动生成练习题
   - 即时反馈答案对错
   - 显示练习结果

3. **查看我的成绩**
   - 查看历史成绩
   - 显示批改方式和时间
   - 计算正确率

#### 3.6.3 AutoDetectMode (自动检测模式)

**文件位置**: `modes/auto_detect_mode.py`

**功能**:

- 检测未批改作业数量
- 检测可用作业数量
- 检测已有成绩记录
- 提供智能操作建议

### 3.7 工具模块 (utils)

#### 3.7.1 输入工具

**文件位置**: `utils/input_utils.py`

**功能函数**:

- `get_valid_problem_count()`: 获取 1-100 的题目数量
- `get_valid_quescnt()`: 获取每行题目数（默认 5）
- `get_student_id()`: 获取学生 ID（支持默认值）
- `get_deadline_input()`: 获取截止时间（验证格式）

#### 3.7.2 显示工具

**文件位置**: `utils/display_utils.py`

**功能函数**:

- `display_problems(problems, show_answers=False)`
  - 格式化显示题目列表
  - 支持每行显示数量设置
  - 可控制是否显示答案

---

## 4. 主程序流程

### 4.1 启动流程

```python
# main.py 主函数流程
1. 创建全局管理器实例
2. 显示主菜单（老师模式/学生模式/自动检测模式/退出）
3. 根据选择进入相应模式
4. 处理异常和中断
```

### 4.2 全局实例

```python
problem_manager = ProblemManager()  # 题目管理器
homework_manager = HomeworkManager()  # 作业管理器
```

---

## 5. 数据流程

### 5.1 作业创建流程

```
老师创建作业 → 生成题目 → 验证题目 → 保存到 homework.json
```

### 5.2 答题批改流程

```
学生选择作业 → 完成答题 → 提交答案 → 保存到 answers.json
老师批改作业 → 计算成绩 → 保存到 grades.json
```

### 5.3 数据关联

```
homework.json: 存储作业基本信息
answers.json: 存储学生提交的答案
grades.json: 存储批改后的成绩
通过 homework_id 和 student_id 关联
```

---

## 6. 错误处理机制

### 6.1 输入验证

- 数字输入验证
- 范围限制验证
- 格式验证（日期格式）
- 空值处理

### 6.2 异常处理

```python
try:
    # 业务逻辑
except ValueError:
    # 输入格式错误
except Exception as e:
    # 其他异常
```

### 6.3 数据完整性

- JSON 文件读写异常处理
- 数据格式验证
- 备份机制（删除操作确认）

---

## 7. 扩展建议

### 7.1 功能扩展

1. **题目类型扩展**

   - 乘法、除法运算
   - 小数运算
   - 括号运算

2. **批改功能增强**

   - 部分正确得分
   - 错题分析报告
   - 批量导入导出

3. **用户管理**
   - 老师账号管理
   - 学生分组管理
   - 权限控制

### 7.2 技术优化

1. **数据库支持**

   - 替换 JSON 文件为数据库
   - 支持并发访问

2. **界面优化**

   - 图形界面
   - Web 界面

3. **部署优化**
   - 多用户支持
   - 云存储

---

## 8. 使用说明

### 8.1 运行要求

- Python 3.6+
- 无需额外依赖包

### 8.2 启动命令

```bash
python main.py
```

### 8.3 数据文件

首次运行会自动创建：

- `homework.json`: 作业数据文件
- `answers.json`: 答案数据文件
- `grades.json`: 成绩数据文件

---

## 9. 维护文档

### 9.1 配置文件

系统无外部配置文件，所有配置在代码中硬编码：

- 题目范围：0-100
- 默认学号：default_student
- 数据文件路径：当前目录

### 9.2 日志记录

系统使用控制台输出记录：

- 成功操作：✅ 符号
- 错误信息：❌ 符号
- 警告信息：⚠️ 符号

### 9.3 数据备份

重要数据操作前会请求确认：

- 删除作业
- 删除成绩记录
- 覆盖数据

---

**文档版本**: 4.0  
**最后更新**: 2025 年  
**维护团队**: 怀化学院 - 计算机 - 软工
