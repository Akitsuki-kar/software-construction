# TkinterMain.py - 算术练习系统GUI主程序
import re
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext, simpledialog
import json
import os
import sys
from datetime import datetime
import threading
import time

# 添加项目路径
sys.path.append(os.path.join(os.path.dirname(__file__), "sec"))

# 导入项目模块
from managers import homework_manager
from managers.homework_manager import HomeworkManager
from managers.problem_manager import ProblemManager
from models.operation_base import OperationBase
from models.exercise import ArithmeticExercise
from models.binary_operation import AdditionOperation, SubtractionOperation
from generators.problem_generator import (
    generate_addition_problems,
    generate_subtraction_problems,
    generate_mixed_problems,
)
from grading.auto_grader import auto_grade_answers
from utils.display_utils import display_problems
from utils.input_utils import (
    get_valid_problem_count,
    get_student_id,
    get_deadline_input,
)


class TkinterUtils:
    """Tkinter工具类，用于替代命令行输入"""

    @staticmethod
    def get_input_dialog(title, prompt, default=""):
        """获取输入对话框"""
        result = simpledialog.askstring(title, prompt, initialvalue=default)
        return result if result is not None else ""

    @staticmethod
    def get_int_dialog(title, prompt, default=10, min_val=1, max_val=100):
        """获取整数输入对话框"""
        while True:
            result = simpledialog.askstring(title, prompt, initialvalue=str(default))
            if result is None:
                return None
            try:
                value = int(result)
                if min_val <= value <= max_val:
                    return value
                messagebox.showerror("错误", f"请输入{min_val}到{max_val}之间的数字")
            except ValueError:
                messagebox.showerror("错误", "请输入有效的数字")

    @staticmethod
    def get_choice_dialog(title, prompt, choices):
        """获取选择对话框"""
        dialog = tk.Toplevel()
        dialog.title(title)
        dialog.geometry("400x300")

        selected = {"value": None}

        tk.Label(dialog, text=prompt, font=("Arial", 12)).pack(pady=20)

        var = tk.StringVar()
        for choice in choices:
            tk.Radiobutton(dialog, text=choice, variable=var, value=choice).pack(
                anchor=tk.W, padx=30
            )

        def submit():
            selected["value"] = var.get()
            dialog.destroy()

        tk.Button(dialog, text="确定", command=submit, width=15).pack(pady=20)

        dialog.wait_window()
        return selected["value"]


class ArithmeticPracticeGUI:
    """算术练习系统主GUI类"""

    def __init__(self, root):
        self.root = root
        self.root.title("算术练习系统")
        self.root.geometry("1000x700")

        # 配置样式
        self.setup_styles()

        # 初始化管理器
        self.problem_manager = ProblemManager()
        self.homework_manager = HomeworkManager()
        self.operation_base = OperationBase()
        self.exercise = ArithmeticExercise()

        # 当前状态
        self.current_user_type = None  # 'teacher' or 'student'
        self.current_student_id = None
        self.current_homework_id = None
        self.current_problems = []
        self.timer_running = False
        self.start_time = None

        # 创建主界面
        self.create_main_interface()

        # 加载数据
        self.load_initial_data()

    def setup_styles(self):
        """配置界面样式"""
        style = ttk.Style()
        style.theme_use("clam")

        # 配置颜色
        self.colors = {
            "primary": "#2E7D32",
            "primary_light": "#4CAF50",
            "secondary": "#1565C0",
            "secondary_light": "#2196F3",
            "accent": "#FF9800",
            "danger": "#D32F2F",
            "warning": "#FFC107",
            "success": "#388E3C",
            "light": "#F5F5F5",
            "dark": "#212121",
        }

    def create_main_interface(self):
        """创建主界面"""
        # 清除现有内容
        for widget in self.root.winfo_children():
            widget.destroy()

        # 创建标题区域
        title_frame = tk.Frame(self.root, bg=self.colors["primary"], height=100)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)

        tk.Label(
            title_frame,
            text="算术练习系统",
            font=("Arial", 32, "bold"),
            bg=self.colors["primary"],
            fg="white",
        ).pack(expand=True)

        tk.Label(
            title_frame,
            text="小学生算术练习与作业管理系统",
            font=("Arial", 14),
            bg=self.colors["primary"],
            fg="white",
        ).pack(pady=(0, 20))

        # 创建模式选择区域
        mode_frame = tk.Frame(self.root, bg=self.colors["light"], padx=20, pady=40)
        mode_frame.pack(fill=tk.BOTH, expand=True)

        tk.Label(
            mode_frame,
            text="请选择使用模式",
            font=("Arial", 18, "bold"),
            bg=self.colors["light"],
        ).pack(pady=(0, 30))

        # 按钮容器
        button_container = tk.Frame(mode_frame, bg=self.colors["light"])
        button_container.pack(expand=True)

        # 老师模式按钮
        teacher_btn = tk.Button(
            button_container,
            text="老师模式\n进入作业管理界面",
            font=("Arial", 16),
            width=20,
            height=4,
            command=self.enter_teacher_mode,
            bg=self.colors["primary_light"],
            fg="white",
            cursor="hand2",
        )
        teacher_btn.pack(side=tk.LEFT, padx=20)

        # 学生模式按钮
        student_btn = tk.Button(
            button_container,
            text="学生模式\n进入练习与作业界面",
            font=("Arial", 16),
            width=20,
            height=4,
            command=self.enter_student_mode,
            bg=self.colors["secondary_light"],
            fg="white",
            cursor="hand2",
        )
        student_btn.pack(side=tk.LEFT, padx=20)

        # 统计信息区域
        stats_frame = tk.Frame(self.root, bg=self.colors["light"], padx=20, pady=20)
        stats_frame.pack(fill=tk.X)

        # 获取统计数据
        all_homework = self.homework_manager.load_all_homework()
        all_answers = self.homework_manager.load_all_answers()

        stats_text = f"系统统计：作业 {len(all_homework)} 个 | "
        stats_text += f"提交记录 {len(all_answers)} 条 | "
        stats_text += f"题库题目 {self.operation_base.get_operations().__len__()} 道"

        tk.Label(
            stats_frame, text=stats_text, font=("Arial", 10), bg=self.colors["light"]
        ).pack()

        # 底部信息
        bottom_frame = tk.Frame(self.root, bg=self.colors["dark"], height=40)
        bottom_frame.pack(fill=tk.X)
        bottom_frame.pack_propagate(False)

        tk.Label(
            bottom_frame,
            text="© 2024 算术练习系统 - 软件构造项目",
            font=("Arial", 9),
            bg=self.colors["dark"],
            fg="white",
        ).pack(side=tk.LEFT, padx=20)

        exit_btn = tk.Button(
            bottom_frame,
            text="退出系统",
            command=self.root.quit,
            bg=self.colors["danger"],
            fg="white",
            cursor="hand2",
        )
        exit_btn.pack(side=tk.RIGHT, padx=20)

    def load_initial_data(self):
        """加载初始数据"""
        try:
            # 确保题库文件存在
            if not os.path.exists("operation_base.csv"):
                self.operation_base.create_default_base()
                print("创建默认题库完成")
        except Exception as e:
            print(f"加载数据时出错: {e}")

    def enter_teacher_mode(self):
        """进入老师模式"""
        self.current_user_type = "teacher"
        self.create_teacher_dashboard()

    def enter_student_mode(self):
        """进入学生模式"""
        self.current_user_type = "student"

        # 获取学生ID
        student_id = self.get_student_id_gui()
        if not student_id:
            messagebox.showwarning("提示", "请输入有效的学生ID")
            return

        self.current_student_id = student_id
        self.create_student_dashboard()

    def get_student_id_gui(self):
        """GUI方式获取学生ID"""
        student_id = TkinterUtils.get_input_dialog("学生登录", "请输入你的学号:")
        return student_id.strip()

    def create_teacher_dashboard(self):
        """创建老师控制面板"""
        # 清除现有内容
        for widget in self.root.winfo_children():
            widget.destroy()

        # 创建顶部菜单栏
        menu_bar = tk.Frame(self.root, bg=self.colors["primary"], height=60)
        menu_bar.pack(fill=tk.X)
        menu_bar.pack_propagate(False)

        # 标题和返回按钮
        title_label = tk.Label(
            menu_bar,
            text="老师工作台",
            font=("Arial", 20, "bold"),
            bg=self.colors["primary"],
            fg="white",
        )
        title_label.pack(side=tk.LEFT, padx=20)

        back_btn = tk.Button(
            menu_bar,
            text="返回主菜单",
            command=self.create_main_interface,
            bg=self.colors["warning"],
            fg="white",
            cursor="hand2",
        )
        back_btn.pack(side=tk.RIGHT, padx=20)

        # 创建主内容区域
        main_container = tk.PanedWindow(self.root, orient=tk.HORIZONTAL, sashwidth=5)
        main_container.pack(fill=tk.BOTH, expand=True)

        # 左侧功能菜单
        left_frame = tk.Frame(main_container, bg=self.colors["light"], width=200)
        main_container.add(left_frame)

        # 功能按钮
        functions = [
            ("📝 创建作业", self.teacher_create_homework_gui),
            ("📋 作业管理", self.teacher_manage_homework),
            ("📊 批改作业", self.teacher_grade_homework),
            ("📚 题库管理", self.teacher_manage_operation_base),
            ("📈 成绩统计", self.teacher_view_statistics),
            ("📤 导出数据", self.teacher_export_data),
            ("⚙️ 系统设置", self.teacher_system_settings),
        ]

        for text, command in functions:
            btn = tk.Button(
                left_frame,
                text=text,
                font=("Arial", 12),
                anchor=tk.W,
                command=command,
                bg=self.colors["light"],
                cursor="hand2",
                relief=tk.FLAT,
            )
            btn.pack(fill=tk.X, pady=2, padx=5)
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg="#E0E0E0"))
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg=self.colors["light"]))

        # 右侧内容区域
        self.teacher_content_frame = tk.Frame(main_container, bg="white")
        main_container.add(self.teacher_content_frame)

        # 显示欢迎信息
        self.show_teacher_welcome()

    def show_teacher_welcome(self):
        """显示老师欢迎信息"""
        for widget in self.teacher_content_frame.winfo_children():
            widget.destroy()

        tk.Label(
            self.teacher_content_frame,
            text="欢迎使用老师工作台",
            font=("Arial", 24, "bold"),
            bg="white",
        ).pack(pady=50)

        # 显示统计信息
        all_homework = self.homework_manager.load_all_homework()
        ungraded = self.homework_manager.get_ungraded_answers_list()

        stats_frame = tk.Frame(self.teacher_content_frame, bg="white")
        stats_frame.pack(pady=20)

        tk.Label(
            stats_frame,
            text=f"📂 作业总数: {len(all_homework)}",
            font=("Arial", 14),
            bg="white",
        ).pack(pady=5)
        tk.Label(
            stats_frame,
            text=f"📝 待批改作业: {len(ungraded)}",
            font=("Arial", 14),
            bg="white",
        ).pack(pady=5)
        tk.Label(
            stats_frame,
            text=f"📚 题库题目: {len(self.operation_base.get_operations())}",
            font=("Arial", 14),
            bg="white",
        ).pack(pady=5)

        # 快速操作按钮
        quick_frame = tk.Frame(self.teacher_content_frame, bg="white")
        quick_frame.pack(pady=30)

        quick_actions = [
            ("快速创建作业", self.teacher_create_homework_gui),
            ("立即批改作业", self.teacher_grade_homework),
            ("查看所有作业", self.teacher_manage_homework),
        ]

        for text, command in quick_actions:
            btn = tk.Button(
                quick_frame,
                text=text,
                font=("Arial", 12),
                width=15,
                command=command,
                bg=self.colors["primary_light"],
                fg="white",
                cursor="hand2",
            )
            btn.pack(side=tk.LEFT, padx=10)

    def teacher_create_homework_gui(self):
        """老师创建作业（GUI版本）"""
        dialog = tk.Toplevel(self.root)
        dialog.title("创建新作业")
        dialog.geometry("600x500")
        dialog.transient(self.root)
        dialog.grab_set()

        # 创建选项卡
        notebook = ttk.Notebook(dialog)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 选项卡1: 从题库选择
        tab1 = ttk.Frame(notebook)
        notebook.add(tab1, text="从题库选择")
        self.create_tab_from_operation_base(tab1, dialog)

        # 选项卡2: 自动生成
        tab2 = ttk.Frame(notebook)
        notebook.add(tab2, text="自动生成")
        self.create_tab_auto_generate(tab2, dialog)

        # 选项卡3: 手动输入
        tab3 = ttk.Frame(notebook)
        notebook.add(tab3, text="手动输入")
        self.create_tab_manual_input(tab3, dialog)

    def create_tab_from_operation_base(self, parent, dialog):
        """创建从题库选择的选项卡"""
        # 获取题库所有题目
        operations = self.operation_base.get_operations()

        tk.Label(parent, text="从题库选择题目", font=("Arial", 12, "bold")).pack(
            pady=10
        )

        # 创建题目列表
        list_frame = tk.Frame(parent)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        listbox = tk.Listbox(
            list_frame,
            selectmode=tk.MULTIPLE,
            yscrollcommand=scrollbar.set,
            font=("Courier", 10),
        )
        listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar.config(command=listbox.yview)

        # 添加题目到列表
        self.operation_list_items = []
        for i, op in enumerate(operations):
            if hasattr(op, "left_operand") and hasattr(op, "right_operand"):
                result = op.calculate()
                if isinstance(op, AdditionOperation):
                    text = f"{i + 1:3d}. {op.left_operand:2d} + {op.right_operand:2d} = {result:3d}"
                else:
                    text = f"{i + 1:3d}. {op.left_operand:2d} - {op.right_operand:2d} = {result:3d}"
                listbox.insert(tk.END, text)
                self.operation_list_items.append(op)

        # 控制按钮
        control_frame = tk.Frame(parent)
        control_frame.pack(pady=10)

        tk.Button(
            control_frame, text="全选", command=lambda: listbox.select_set(0, tk.END)
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            control_frame,
            text="清空选择",
            command=lambda: listbox.selection_clear(0, tk.END),
        ).pack(side=tk.LEFT, padx=5)

        def submit():
            selected_indices = listbox.curselection()
            if not selected_indices:
                messagebox.showwarning("警告", "请至少选择一道题目")
                return

            selected_operations = [
                self.operation_list_items[i] for i in selected_indices
            ]
            problems = []

            for op in selected_operations:
                result = op.calculate()
                if isinstance(op, AdditionOperation):
                    problems.append(
                        f"{op.left_operand} + {op.right_operand} = {result}"
                    )
                else:
                    problems.append(
                        f"{op.left_operand} - {op.right_operand} = {result}"
                    )

            self.finalize_homework_creation(problems, dialog)

        tk.Button(
            parent,
            text="使用选中题目创建作业",
            command=submit,
            bg=self.colors["success"],
            fg="white",
        ).pack(pady=10)

    def create_tab_auto_generate(self, parent, dialog):
        """创建自动生成的选项卡"""
        tk.Label(parent, text="自动生成题目", font=("Arial", 12, "bold")).pack(pady=10)

        # 题目类型选择
        type_frame = tk.Frame(parent)
        type_frame.pack(pady=10)

        tk.Label(type_frame, text="题目类型:").pack(side=tk.LEFT, padx=5)

        self.problem_type_var = tk.StringVar(value="mixed")
        tk.Radiobutton(
            type_frame, text="加减混合", variable=self.problem_type_var, value="mixed"
        ).pack(side=tk.LEFT, padx=5)
        tk.Radiobutton(
            type_frame, text="加法", variable=self.problem_type_var, value="addition"
        ).pack(side=tk.LEFT, padx=5)
        tk.Radiobutton(
            type_frame, text="减法", variable=self.problem_type_var, value="subtraction"
        ).pack(side=tk.LEFT, padx=5)

        # 题目数量
        count_frame = tk.Frame(parent)
        count_frame.pack(pady=10)

        tk.Label(count_frame, text="题目数量:").pack(side=tk.LEFT, padx=5)

        self.problem_count_var = tk.StringVar(value="20")
        tk.Spinbox(
            count_frame, from_=1, to=100, textvariable=self.problem_count_var, width=10
        ).pack(side=tk.LEFT, padx=5)

        def preview():
            try:
                count = int(self.problem_count_var.get())
                ptype = self.problem_type_var.get()

                # 生成预览题目
                if ptype == "addition":
                    problems = generate_addition_problems(5)  # 只预览5道
                elif ptype == "subtraction":
                    problems = generate_subtraction_problems(5)
                else:
                    problems = generate_mixed_problems(5)

                # 显示预览
                preview_window = tk.Toplevel(dialog)
                preview_window.title("题目预览")
                preview_window.geometry("400x300")

                tk.Label(
                    preview_window, text="题目预览（前5道）", font=("Arial", 12, "bold")
                ).pack(pady=10)

                text_area = scrolledtext.ScrolledText(
                    preview_window, width=50, height=15
                )
                text_area.pack(padx=10, pady=10)

                for i, problem in enumerate(problems, 1):
                    text_area.insert(tk.END, f"{i}. {problem}\n")

                text_area.config(state="disabled")

            except Exception as e:
                messagebox.showerror("错误", f"生成预览失败: {e}")

        tk.Button(parent, text="预览题目", command=preview).pack(pady=5)

        def submit():
            try:
                count = int(self.problem_count_var.get())
                ptype = self.problem_type_var.get()

                if ptype == "addition":
                    problems = generate_addition_problems(count)
                elif ptype == "subtraction":
                    problems = generate_subtraction_problems(count)
                else:
                    problems = generate_mixed_problems(count)

                self.finalize_homework_creation(problems, dialog)

            except Exception as e:
                messagebox.showerror("错误", f"生成题目失败: {e}")

        tk.Button(
            parent,
            text="生成并创建作业",
            command=submit,
            bg=self.colors["success"],
            fg="white",
        ).pack(pady=10)

    def create_tab_manual_input(self, parent, dialog):
        """创建手动输入的选项卡"""
        tk.Label(parent, text="手动输入题目", font=("Arial", 12, "bold")).pack(pady=10)

        tk.Label(
            parent, text="每行输入一道题目，格式如：23 + 45 = 68 或 67 - 29 = 38"
        ).pack(pady=5)

        text_area = scrolledtext.ScrolledText(parent, width=60, height=15)
        text_area.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

        # 添加示例
        example = """示例：
1. 12 + 34 = 46
2. 56 - 23 = 33
3. 45 + 15 = 60
4. 78 - 29 = 49
5. 31 + 42 = 73"""

        text_area.insert(tk.END, example)

        # 导入验证函数
        from validators.problem_validator import validate_problems

        def submit():
            content = text_area.get("1.0", tk.END).strip()
            if not content or content == example:
                messagebox.showwarning("警告", "请输入题目内容")
                return

            lines = content.split("\n")
            problems_with_lines = []
            problems = []
            line_numbers = []

            for line_num, line in enumerate(lines, 1):
                line = line.strip()
                if not line:
                    continue

                # 跳过示例行
                if (
                    line.startswith("示例：")
                    or line.startswith("1.")
                    and "示例" in content
                ):
                    continue

                original_line = line
                # 移除行号
                if ". " in line:
                    line = line.split(". ", 1)[1]

                problems_with_lines.append((original_line, line, line_num))
                problems.append(line)
                line_numbers.append(line_num)

            if not problems:
                messagebox.showwarning("警告", "没有有效的题目")
                return

            # 验证题目
            valid_problems, invalid_problems_with_msg = validate_problems(problems)

            # 收集无效题目的行号和错误信息
            invalid_lines = []
            if invalid_problems_with_msg:
                for i, (problem, error_msg) in enumerate(invalid_problems_with_msg):
                    # 找到对应的原始行号
                    original_line, _, line_num = problems_with_lines[i]
                    invalid_lines.append(
                        f"第{line_num}行: {original_line} - {error_msg}"
                    )

                # 显示错误信息
                error_msg = "检测到以下问题：\n\n" + "\n".join(invalid_lines)
                messagebox.showerror("题目验证失败", error_msg)
                return

            # 如果所有题目都通过验证，继续创建作业
            self.finalize_homework_creation(valid_problems, dialog)

        tk.Button(
            parent,
            text="创建作业",
            command=submit,
            bg=self.colors["success"],
            fg="white",
        ).pack(pady=10)

    def create_deadline_selector(self, parent, initial_deadline=None):
        """创建一个截止时间选择器组件"""
        from datetime import datetime, timedelta
        import calendar

        # 创建一个框架来容纳截止时间选择器
        deadline_frame = tk.Frame(parent)
        deadline_frame.pack(fill=tk.X, padx=20, pady=10)

        # 截止时间变量
        deadline_var = tk.StringVar(value=initial_deadline if initial_deadline else "")
        selected_option_var = tk.StringVar(value="")

        # 常用选项框架
        favorites_frame = tk.Frame(deadline_frame)
        favorites_frame.pack(fill=tk.X, pady=5)
        tk.Label(favorites_frame, text="常用选项:", font=("Arial", 10, "bold")).pack(
            anchor=tk.W
        )

        # 读取用户偏好
        user_favorites = self.load_user_deadline_favorites()
        favorite_buttons = []

        # 创建常用选项按钮
        for fav_name, fav_time in user_favorites.items():
            try:
                fav_datetime = datetime.strptime(fav_time, "%Y-%m-%d %H:%M:%S")
                if fav_datetime > datetime.now():
                    btn = tk.Button(
                        favorites_frame,
                        text=fav_name,
                        command=lambda t=fav_time: deadline_var.set(t),
                    )
                    btn.pack(side=tk.LEFT, padx=5, pady=5)
                    favorite_buttons.append(btn)
            except:
                pass

        # 短期选项
        short_term_frame = tk.LabelFrame(
            deadline_frame, text="短期选项", font=("Arial", 10, "bold")
        )
        short_term_frame.pack(fill=tk.X, pady=5)

        # 计算短期选项时间
        now = datetime.now()
        short_options = {
            "1小时后": now + timedelta(hours=1),
            "3小时后": now + timedelta(hours=3),
            "5小时后": now + timedelta(hours=5),
            "今天18:00": now.replace(hour=18, minute=0, second=0, microsecond=0),
            "今天22:00": now.replace(hour=22, minute=0, second=0, microsecond=0),
        }

        # 创建短期选项按钮
        for option_name, option_time in short_options.items():
            if option_time > now:
                btn = tk.Button(
                    short_term_frame,
                    text=option_name,
                    command=lambda t=option_time.strftime(
                        "%Y-%m-%d %H:%M:%S"
                    ): deadline_var.set(t),
                )
                btn.pack(side=tk.LEFT, padx=5, pady=5)
            else:
                btn = tk.Button(short_term_frame, text=option_name, state=tk.DISABLED)
                btn.pack(side=tk.LEFT, padx=5, pady=5)

        # 中期选项
        medium_term_frame = tk.LabelFrame(
            deadline_frame, text="中期选项", font=("Arial", 10, "bold")
        )
        medium_term_frame.pack(fill=tk.X, pady=5)

        # 计算中期选项时间
        tomorrow = now + timedelta(days=1)
        day_after_tomorrow = now + timedelta(days=2)
        medium_options = {
            "明天9:00": tomorrow.replace(hour=9, minute=0, second=0, microsecond=0),
            "明天12:00": tomorrow.replace(hour=12, minute=0, second=0, microsecond=0),
            "明天18:00": tomorrow.replace(hour=18, minute=0, second=0, microsecond=0),
            "后天9:00": day_after_tomorrow.replace(
                hour=9, minute=0, second=0, microsecond=0
            ),
        }

        # 创建中期选项按钮
        for option_name, option_time in medium_options.items():
            if option_time > now:
                btn = tk.Button(
                    medium_term_frame,
                    text=option_name,
                    command=lambda t=option_time.strftime(
                        "%Y-%m-%d %H:%M:%S"
                    ): deadline_var.set(t),
                )
                btn.pack(side=tk.LEFT, padx=5, pady=5)
            else:
                btn = tk.Button(medium_term_frame, text=option_name, state=tk.DISABLED)
                btn.pack(side=tk.LEFT, padx=5, pady=5)

        # 长期选项
        long_term_frame = tk.LabelFrame(
            deadline_frame, text="长期选项", font=("Arial", 10, "bold")
        )
        long_term_frame.pack(fill=tk.X, pady=5)

        # 计算长期选项时间
        # 本周五
        days_until_friday = (4 - now.weekday()) % 7  # 4 表示星期五
        this_friday = now + timedelta(days=days_until_friday)
        this_friday_18 = this_friday.replace(hour=18, minute=0, second=0, microsecond=0)

        # 下周一
        days_until_next_monday = (7 - now.weekday()) % 7 + 1  # +1 确保是下周一
        next_monday = now + timedelta(days=days_until_next_monday)
        next_monday_9 = next_monday.replace(hour=9, minute=0, second=0, microsecond=0)

        long_options = {
            "本周五18:00": this_friday_18,
            "下周一9:00": next_monday_9,
        }

        # 创建长期选项按钮
        for option_name, option_time in long_options.items():
            if option_time > now:
                btn = tk.Button(
                    long_term_frame,
                    text=option_name,
                    command=lambda t=option_time.strftime(
                        "%Y-%m-%d %H:%M:%S"
                    ): deadline_var.set(t),
                )
                btn.pack(side=tk.LEFT, padx=5, pady=5)
            else:
                btn = tk.Button(long_term_frame, text=option_name, state=tk.DISABLED)
                btn.pack(side=tk.LEFT, padx=5, pady=5)

        # 自定义选项
        custom_frame = tk.LabelFrame(
            deadline_frame, text="自定义日期时间", font=("Arial", 10, "bold")
        )
        custom_frame.pack(fill=tk.X, pady=5)

        custom_input_frame = tk.Frame(custom_frame)
        custom_input_frame.pack(fill=tk.X, padx=10, pady=10)

        tk.Label(custom_input_frame, text="日期时间:").pack(side=tk.LEFT, padx=5)
        custom_entry = tk.Entry(custom_input_frame, textvariable=deadline_var, width=25)
        custom_entry.pack(side=tk.LEFT, padx=5)
        tk.Label(custom_input_frame, text="格式: YYYY-MM-DD HH:MM:SS").pack(
            side=tk.LEFT, padx=5
        )

        # 倒计时显示
        countdown_frame = tk.Frame(deadline_frame)
        countdown_frame.pack(fill=tk.X, pady=5)
        tk.Label(countdown_frame, text="倒计时:").pack(side=tk.LEFT, padx=5)
        countdown_var = tk.StringVar(value="")
        tk.Label(
            countdown_frame,
            textvariable=countdown_var,
            font=("Arial", 10, "bold"),
            fg="red",
        ).pack(side=tk.LEFT, padx=5)

        # 更新倒计时
        def update_countdown():
            try:
                if deadline_var.get():
                    deadline_time = datetime.strptime(
                        deadline_var.get(), "%Y-%m-%d %H:%M:%S"
                    )
                    now = datetime.now()
                    if deadline_time > now:
                        delta = deadline_time - now
                        days = delta.days
                        hours, remainder = divmod(delta.seconds, 3600)
                        minutes, seconds = divmod(remainder, 60)
                        countdown_var.set(
                            f"还有 {days}天{hours}小时{minutes}分钟{seconds}秒截止"
                        )
                    else:
                        countdown_var.set("已截止")
                else:
                    countdown_var.set("")
            except:
                countdown_var.set("无效时间格式")

            deadline_frame.after(1000, update_countdown)  # 每秒更新一次

        update_countdown()

        return deadline_var

    def load_user_deadline_favorites(self):
        """加载用户的截止时间偏好"""
        try:
            if os.path.exists("user_favorites.json"):
                with open("user_favorites.json", "r", encoding="utf-8") as f:
                    data = json.load(f)
                    return data.get("deadline_favorites", {})
        except:
            pass
        return {
            "常用1": "2024-12-31 23:59:59",  # 默认值，会在运行时更新
            "常用2": "2024-12-31 23:59:59",  # 默认值，会在运行时更新
        }

    def save_user_deadline_favorites(self, favorites):
        """保存用户的截止时间偏好"""
        try:
            with open("user_favorites.json", "w", encoding="utf-8") as f:
                json.dump(
                    {"deadline_favorites": favorites}, f, ensure_ascii=False, indent=2
                )
        except Exception as e:
            print(f"保存用户偏好失败: {e}")

    def finalize_homework_creation(self, problems, dialog):
        """完成作业创建的最后步骤"""
        # 获取作业名称和截止时间
        name_dialog = tk.Toplevel(dialog)
        name_dialog.title("作业信息")
        name_dialog.geometry("600x700")  # 增大对话框尺寸
        name_dialog.transient(dialog)
        name_dialog.grab_set()

        tk.Label(name_dialog, text="请输入作业信息", font=("Arial", 12, "bold")).pack(
            pady=20
        )

        tk.Label(name_dialog, text="作业名称（可选）:").pack(pady=5)
        name_var = tk.StringVar()
        tk.Entry(name_dialog, textvariable=name_var, width=30).pack(pady=5)

        tk.Label(name_dialog, text="截止时间:").pack(pady=5)
        deadline_var = self.create_deadline_selector(name_dialog)

        def create():
            homework_name = name_var.get().strip()
            deadline = deadline_var.get().strip()

            # 如果有作业名称，添加到第一行
            final_problems = problems.copy()
            if homework_name:
                final_problems.insert(0, f"# {homework_name}")

            # 保存作业
            try:
                if deadline:
                    homework_id = self.homework_manager.save_homework(
                        final_problems, deadline
                    )
                else:
                    homework_id = self.homework_manager.save_homework(final_problems)

                if homework_id:
                    messagebox.showinfo(
                        "成功",
                        f"作业创建成功！\n作业ID: {homework_id}\n题目数量: {len(problems)}",
                    )
                    # 保存用户偏好
                    if deadline:
                        favorites = self.load_user_deadline_favorites()
                        favorites["常用1"] = deadline  # 简单的偏好记忆策略
                        self.save_user_deadline_favorites(favorites)
                    name_dialog.destroy()
                    dialog.destroy()
                    self.teacher_view_homework_details(homework_id)
                else:
                    messagebox.showerror("错误", "作业创建失败")
            except Exception as e:
                messagebox.showerror("错误", f"保存作业失败: {e}")

        tk.Button(
            name_dialog,
            text="创建",
            command=create,
            bg=self.colors["success"],
            fg="white",
        ).pack(pady=20)

    def teacher_manage_homework(self):
        """老师管理作业"""
        # 清除内容区域
        for widget in self.teacher_content_frame.winfo_children():
            widget.destroy()

        tk.Label(
            self.teacher_content_frame, text="作业管理", font=("Arial", 18, "bold")
        ).pack(pady=20)

        # 获取所有作业
        all_homework = self.homework_manager.load_all_homework()

        if not all_homework:
            tk.Label(
                self.teacher_content_frame, text="暂无作业", font=("Arial", 14)
            ).pack(pady=50)
            return

        # 创建作业列表
        list_frame = tk.Frame(self.teacher_content_frame)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # 创建Treeview
        columns = ("作业ID", "题目数量", "创建时间", "截止时间", "状态")
        tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=15)

        # 设置列
        for col in columns:
            tree.heading(col, text=col)
            if col == "作业ID":
                tree.column(col, width=120)
            elif col == "题目数量":
                tree.column(col, width=80)
            elif col == "状态":
                tree.column(col, width=80)
            else:
                tree.column(col, width=150)

        # 添加滚动条
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)

        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # 添加查看成绩按钮
        def view_grade():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("提示", "请选择一条记录")
                return

            item = tree.item(selected[0])
            values = item["values"]
            hw_id = values[0]
            print(values)

            # 加载成绩数据
            all_grades = self.homework_manager.load_all_grades()
            grade_key = f"^{hw_id}_.*"

            # 收集该作业的所有成绩记录
            grade_records = []
            for key, record in all_grades.items():
                if re.match(grade_key, key):
                    grade_records.append(record)
            
            if not grade_records:
                messagebox.showwarning("提示", "该作业没有批改记录")
                return
            
            # 创建成绩列表窗口
            grade_list_window = tk.Toplevel(self.root)
            grade_list_window.title(f"作业成绩列表 - {hw_id}")
            grade_list_window.geometry("700x500")
            grade_list_window.transient(self.root)
            grade_list_window.grab_set()

            # 显示成绩概览
            overview_frame = tk.Frame(grade_list_window, relief=tk.RIDGE, borderwidth=2)
            overview_frame.pack(fill=tk.X, padx=20, pady=10)

            tk.Label(overview_frame, text="作业成绩概览", font=("Arial", 14, "bold")).pack(
                pady=10
            )
            tk.Label(
                overview_frame, 
                text=f"作业ID: {hw_id}\n批改学生数: {len(grade_records)}", 
                font=("Arial", 12), 
                justify=tk.LEFT
            ).pack(padx=20, pady=10)

            # 创建Treeview显示所有学生成绩
            grade_list_frame = tk.Frame(grade_list_window)
            grade_list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

            # 定义列
            grade_columns = ("学生ID", "得分", "题目总数", "正确率", "批改方式", "批改时间")
            grade_tree = ttk.Treeview(
                grade_list_frame, columns=grade_columns, show="headings", height=15
            )

            # 设置列宽和标题
            grade_tree.heading("学生ID", text="学生ID")
            grade_tree.heading("得分", text="得分")
            grade_tree.heading("题目总数", text="题目总数")
            grade_tree.heading("正确率", text="正确率")
            grade_tree.heading("批改方式", text="批改方式")
            grade_tree.heading("批改时间", text="批改时间")

            grade_tree.column("学生ID", width=100)
            grade_tree.column("得分", width=80)
            grade_tree.column("题目总数", width=80)
            grade_tree.column("正确率", width=100)
            grade_tree.column("批改方式", width=100)
            grade_tree.column("批改时间", width=150)

            # 添加滚动条
            grade_scrollbar = ttk.Scrollbar(
                grade_list_frame, orient=tk.VERTICAL, command=grade_tree.yview
            )
            grade_tree.configure(yscrollcommand=grade_scrollbar.set)

            grade_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            grade_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

            # 添加成绩数据到Treeview
            for record in grade_records:
                student_id = record.get("student_id", "未知")
                grade_data = record.get("grade_data", {})
                score = grade_data.get("score", 0)
                total = grade_data.get("total", 0)
                percentage = grade_data.get("percentage", 0.0)
                grading_method = "手动" if grade_data.get("grading_method") == "manual" else "自动"
                graded_at = record.get("graded_at", "未知")

                grade_tree.insert(
                    "",
                    tk.END,
                    values=(student_id, score, total, f"{percentage:.1f}%", grading_method, graded_at),
                    tags=(student_id,)
                )

            # 查看详情按钮
            def view_student_grade():
                selected_student = grade_tree.selection()
                if not selected_student:
                    messagebox.showwarning("提示", "请选择一个学生")
                    return

                item = grade_tree.item(selected_student[0])
                student_id = item["values"][0]
                
                # 找到对应的成绩记录
                selected_record = None
                for record in grade_records:
                    if record.get("student_id") == student_id:
                        selected_record = record
                        break

                if not selected_record:
                    messagebox.showerror("错误", "未找到该学生的成绩记录")
                    return

                grade_data = selected_record.get("grade_data", {})

                # 显示学生成绩详情
                student_grade_window = tk.Toplevel(grade_list_window)
                student_grade_window.title(f"学生成绩详情 - {hw_id} - {student_id}")
                student_grade_window.geometry("600x500")
                student_grade_window.transient(grade_list_window)
                student_grade_window.grab_set()

                # 成绩概览
                overview_frame = tk.Frame(student_grade_window, relief=tk.RIDGE, borderwidth=2)
                overview_frame.pack(fill=tk.X, padx=20, pady=10)

                score = grade_data.get("score", 0)
                total = grade_data.get("total", 0)
                percentage = grade_data.get("percentage", 0.0)
                grading_method = "手动" if grade_data.get("grading_method") == "manual" else "自动"
                graded_at = selected_record.get("graded_at", "未知")

                overview_text = f"学生: {student_id}\n"
                overview_text += f"作业: {hw_id}\n"
                overview_text += f"得分: {score}/{total} ({percentage:.1f}%)\n"
                overview_text += f"批改方式: {grading_method}\n"
                overview_text += f"批改时间: {graded_at}\n"

                tk.Label(overview_frame, text="成绩概览", font=("Arial", 14, "bold")).pack(
                    pady=10
                )
                tk.Label(
                    overview_frame, text=overview_text, font=("Arial", 12), justify=tk.LEFT
                ).pack(padx=20, pady=10)

                # 成绩详情
                details_frame = tk.Frame(student_grade_window)
                details_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

                tk.Label(
                    details_frame, text="题目批改详情", font=("Arial", 14, "bold")
                ).pack(pady=10)

                # 创建Treeview显示题目批改详情
                detail_columns = ("题号", "学生答案", "正确答案", "结果")
                detail_tree = ttk.Treeview(
                    details_frame, columns=detail_columns, show="headings", height=10
                )

                for col in detail_columns:
                    detail_tree.heading(col, text=col)
                    detail_tree.column(col, width=150)

                # 设置列宽
                detail_tree.column("学生答案", width=200)
                detail_tree.column("正确答案", width=200)

                # 添加滚动条
                detail_scrollbar = ttk.Scrollbar(
                    details_frame, orient=tk.VERTICAL, command=detail_tree.yview
                )
                detail_tree.configure(yscrollcommand=detail_scrollbar.set)

                detail_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
                detail_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

                # 添加题目批改详情数据
                details = grade_data.get("details", {})
                for problem_id, detail in details.items():
                    student_answer = detail.get("student_answer", "未作答")
                    correct_answer = detail.get("correct_answer", "未知")
                    is_correct = "正确" if detail.get("is_correct", False) else "错误"

                    detail_tree.insert(
                        "",
                        tk.END,
                        values=(problem_id, student_answer, correct_answer, is_correct),
                    )

            # 添加查看详情按钮
            tk.Button(
                grade_list_window,
                text="查看详情",
                command=view_student_grade,
                bg=self.colors["secondary_light"],
                fg="white",
                cursor="hand2"
            ).pack(pady=10)

            # 关闭按钮
            tk.Button(
                grade_list_window,
                text="关闭",
                command=grade_list_window.destroy,
                bg=self.colors["dark"],
                fg="white",
                cursor="hand2"
            ).pack(pady=5)

        # 添加查看成绩按钮
        button_frame = tk.Frame(self.teacher_content_frame)
        button_frame.pack(pady=10)

        tk.Button(
            button_frame,
            text="查看成绩",
            command=view_grade,
            bg=self.colors["primary"],
            fg="white",
        ).pack()

        # 添加数据
        for hw_id, hw_data in all_homework.items():
            problems = hw_data.get("problems", [])
            created = hw_data.get("created_at", "未知")
            deadline = hw_data.get("deadline", "无")

            # 计算状态
            status = "进行中"
            if deadline and deadline != "无":
                try:
                    deadline_time = datetime.strptime(deadline, "%Y-%m-%d %H:%M:%S")
                    if datetime.now() > deadline_time:
                        status = "已截止"
                except:
                    pass

            # 移除作业名称行
            actual_count = len([p for p in problems if not p.startswith("#")])

            tree.insert(
                "", tk.END, values=(hw_id, actual_count, created, deadline, status)
            )

        # 操作按钮框架
        button_frame = tk.Frame(self.teacher_content_frame)
        button_frame.pack(pady=10)

        def view_details():
            selection = tree.selection()
            if not selection:
                messagebox.showwarning("提示", "请选择一个作业")
                return

            item = tree.item(selection[0])
            hw_id = item["values"][0]
            self.teacher_view_homework_details(hw_id)

        def delete_homework():
            selection = tree.selection()
            if not selection:
                messagebox.showwarning("提示", "请选择一个作业")
                return

            item = tree.item(selection[0])
            hw_id = item["values"][0]

            confirm = messagebox.askyesno(
                "确认", f"确定要删除作业 {hw_id} 吗？\n这将同时删除相关的答案和成绩。"
            )
            if confirm:
                if self.homework_manager.delete_homework(hw_id):
                    messagebox.showinfo("成功", "作业已删除")
                    self.teacher_manage_homework()  # 刷新列表
                else:
                    messagebox.showerror("错误", "删除失败")

        def update_deadline():
            selection = tree.selection()
            if not selection:
                messagebox.showwarning("提示", "请选择一个作业")
                return

            item = tree.item(selection[0])
            hw_id = item["values"][0]
            self.teacher_update_deadline(hw_id)

        tk.Button(
            button_frame,
            text="查看详情",
            command=view_details,
            bg=self.colors["primary_light"],
            fg="white",
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            button_frame,
            text="更新截止时间",
            command=update_deadline,
            bg=self.colors["accent"],
            fg="white",
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            button_frame,
            text="删除作业",
            command=delete_homework,
            bg=self.colors["danger"],
            fg="white",
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            button_frame,
            text="刷新列表",
            command=self.teacher_manage_homework,
            bg=self.colors["secondary_light"],
            fg="white",
        ).pack(side=tk.LEFT, padx=5)

    def teacher_view_homework_details(self, homework_id):
        """查看作业详情"""
        hw_data = self.homework_manager.load_homework(homework_id)
        if not hw_data:
            messagebox.showerror("错误", "作业不存在")
            return

        # 清除内容区域
        for widget in self.teacher_content_frame.winfo_children():
            widget.destroy()

        # 返回按钮
        back_frame = tk.Frame(self.teacher_content_frame)
        back_frame.pack(fill=tk.X, padx=10, pady=10)

        tk.Button(
            back_frame,
            text="← 返回作业列表",
            command=self.teacher_manage_homework,
            bg=self.colors["secondary_light"],
            fg="white",
        ).pack(anchor=tk.W)

        # 作业信息
        info_frame = tk.Frame(
            self.teacher_content_frame, relief=tk.RIDGE, borderwidth=2
        )
        info_frame.pack(fill=tk.X, padx=20, pady=10)

        tk.Label(
            info_frame, text=f"作业详情 - {homework_id}", font=("Arial", 16, "bold")
        ).pack(pady=10)

        # 提取作业名称
        homework_name = "未命名作业"
        problems = hw_data.get("problems", [])
        actual_problems = []

        for problem in problems:
            if problem.startswith("#"):
                homework_name = problem[1:].strip()
            else:
                actual_problems.append(problem)

        info_text = f"作业名称: {homework_name}\n"
        info_text += f"创建时间: {hw_data.get('created_at', '未知')}\n"
        info_text += f"截止时间: {hw_data.get('deadline', '无')}\n"
        info_text += f"题目数量: {len(actual_problems)}\n"

        tk.Label(info_frame, text=info_text, font=("Arial", 12), justify=tk.LEFT).pack(
            pady=10, padx=20, anchor=tk.W
        )

        # 题目列表
        tk.Label(
            self.teacher_content_frame, text="题目列表", font=("Arial", 14, "bold")
        ).pack(pady=(20, 10))

        # 创建滚动文本框显示题目
        text_frame = tk.Frame(self.teacher_content_frame)
        text_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        text_area = scrolledtext.ScrolledText(
            text_frame, width=80, height=20, font=("Courier", 10)
        )
        text_area.pack(fill=tk.BOTH, expand=True)

        for i, problem in enumerate(actual_problems, 1):
            text_area.insert(tk.END, f"{i:3d}. {problem}\n")

        text_area.config(state="disabled")

    def teacher_update_deadline(self, homework_id):
        """更新作业截止时间"""
        # 获取当前作业信息
        homework = self.homework_manager.load_homework(homework_id)
        current_deadline = homework.get("deadline", "") if homework else ""

        dialog = tk.Toplevel(self.root)
        dialog.title("更新截止时间")
        dialog.geometry("600x700")  # 增大对话框尺寸
        dialog.transient(self.root)
        dialog.grab_set()

        tk.Label(
            dialog,
            text=f"更新作业 {homework_id} 的截止时间",
            font=("Arial", 12, "bold"),
        ).pack(pady=20)

        if current_deadline:
            tk.Label(dialog, text=f"当前截止时间: {current_deadline}").pack(pady=5)
        else:
            tk.Label(dialog, text="当前截止时间: 无").pack(pady=5)

        tk.Label(dialog, text="新截止时间:").pack(pady=10)
        deadline_var = self.create_deadline_selector(
            dialog, initial_deadline=current_deadline
        )

        def update():
            new_deadline = deadline_var.get().strip()
            if not new_deadline:
                messagebox.showwarning("警告", "请输入截止时间")
                return

            try:
                # 验证时间格式
                datetime.strptime(new_deadline, "%Y-%m-%d %H:%M:%S")
            except ValueError:
                messagebox.showerror(
                    "错误", "时间格式不正确，请使用：YYYY-MM-DD HH:MM:SS"
                )
                return

            if self.homework_manager.update_homework_deadline(
                homework_id, new_deadline
            ):
                messagebox.showinfo("成功", "截止时间已更新")
                # 保存用户偏好
                favorites = self.load_user_deadline_favorites()
                favorites["常用1"] = new_deadline  # 简单的偏好记忆策略
                self.save_user_deadline_favorites(favorites)
                dialog.destroy()
                self.teacher_manage_homework()  # 刷新列表
            else:
                messagebox.showerror("错误", "更新失败")

        tk.Button(
            dialog, text="更新", command=update, bg=self.colors["success"], fg="white"
        ).pack(pady=20)

    def teacher_grade_homework(self):
        """老师批改作业"""
        # 清除内容区域
        for widget in self.teacher_content_frame.winfo_children():
            widget.destroy()

        tk.Label(
            self.teacher_content_frame, text="作业批改", font=("Arial", 18, "bold")
        ).pack(pady=20)

        # 获取未批改的作业
        ungraded = self.homework_manager.get_ungraded_answers_list()

        if not ungraded:
            tk.Label(
                self.teacher_content_frame, text="暂无待批改的作业", font=("Arial", 14)
            ).pack(pady=50)

            tk.Button(
                self.teacher_content_frame,
                text="查看所有提交",
                command=self.teacher_view_all_submissions,
                bg=self.colors["primary_light"],
                fg="white",
            ).pack(pady=10)
            return

        tk.Label(
            self.teacher_content_frame,
            text=f"共有 {len(ungraded)} 份作业待批改",
            font=("Arial", 14),
        ).pack(pady=10)

        # 创建待批改作业列表
        list_frame = tk.Frame(self.teacher_content_frame)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # 创建Treeview
        columns = ("作业ID", "学生ID", "提交时间", "题目数量")
        tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=10)

        for col in columns:
            tree.heading(col, text=col)
            if col == "题目数量":
                tree.column(col, width=80)
            else:
                tree.column(col, width=150)

        # 添加滚动条
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)

        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # 添加数据
        for item in ungraded:
            hw_id = item.get("homework_id", "未知")
            student_id = item.get("student_id", "未知")
            submitted = item.get("submitted_at", "未知")
            answer_count = item.get("problem_count", 0)

            tree.insert("", tk.END, values=(hw_id, student_id, submitted, answer_count))

        # 操作按钮
        button_frame = tk.Frame(self.teacher_content_frame)
        button_frame.pack(pady=10)

        def grade_selected():
            selection = tree.selection()
            if not selection:
                messagebox.showwarning("提示", "请选择要批改的作业")
                return

            item = tree.item(selection[0])
            hw_id = item["values"][0]
            student_id = item["values"][1]

            # 让用户选择批改方式
            grade_method = messagebox.askquestion(
                "选择批改方式", "请选择批改方式：\n是 - 自动批改\n否 - 手动批改"
            )

            if grade_method == "yes":
                self.teacher_auto_grade(hw_id, student_id)
            else:
                self.teacher_manual_grade(hw_id, student_id)

        def auto_grade_all():
            confirm = messagebox.askyesno(
                "确认", f"确定要自动批改所有 {len(ungraded)} 份作业吗？"
            )
            if not confirm:
                return

            success_count = 0
            for item in ungraded:
                hw_id = item.get("homework_id")
                student_id = item.get("student_id")
                if hw_id and student_id:
                    if self.perform_auto_grading(hw_id, student_id):
                        success_count += 1

            messagebox.showinfo(
                "完成", f"自动批改完成！\n成功批改: {success_count}/{len(ungraded)}"
            )
            self.teacher_grade_homework()  # 刷新列表

        tk.Button(
            button_frame,
            text="批改选中作业",
            command=grade_selected,
            bg=self.colors["success"],
            fg="white",
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            button_frame,
            text="批量批改所有",
            command=auto_grade_all,
            bg=self.colors["accent"],
            fg="white",
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            button_frame,
            text="查看所有提交",
            command=self.teacher_view_all_submissions,
            bg=self.colors["primary_light"],
            fg="white",
        ).pack(side=tk.LEFT, padx=5)

    def teacher_auto_grade(self, homework_id, student_id):
        """自动批改指定作业"""
        # 执行自动批改
        if self.perform_auto_grading(homework_id, student_id):
            # 显示批改结果
            self.show_grade_result_gui(homework_id, student_id)

    def perform_auto_grading(self, homework_id, student_id):
        """执行自动批改"""
        try:
            # 加载作业题目
            hw_data = self.homework_manager.load_homework(homework_id)
            if not hw_data:
                messagebox.showerror("错误", "作业不存在")
                return False

            # 过滤掉作业名称行
            problems = [p for p in hw_data.get("problems", []) if not p.startswith("#")]

            # 加载学生答案
            all_answers = self.homework_manager.load_all_answers()
            answer_key = f"{homework_id}_{student_id}"

            if answer_key not in all_answers:
                messagebox.showerror("错误", "答案不存在")
                return False

            student_answers = all_answers[answer_key]

            # 自动批改 - 传入正确的学生答案字典
            grade_data = auto_grade_answers(problems, student_answers["answers"])

            # 保存成绩
            self.homework_manager.save_grade(homework_id, student_id, grade_data)

            return True

        except Exception as e:
            messagebox.showerror("错误", f"批改失败: {e}")
            return False

    def show_grade_result_gui(self, homework_id, student_id):
        """显示批改结果（GUI版本）"""
        # 这里我们直接显示成功信息，详细结果可以在成绩查看中查看
        messagebox.showinfo(
            "批改完成", f"作业 {homework_id} - 学生 {student_id} 批改完成！"
        )

    def teacher_manual_grade(self, homework_id, student_id):
        """手动批改作业（GUI版本）"""
        try:
            # 加载作业题目
            hw_data = self.homework_manager.load_homework(homework_id)
            if not hw_data:
                messagebox.showerror("错误", "作业不存在")
                return

            # 过滤掉作业名称行
            problems = [p for p in hw_data.get("problems", []) if not p.startswith("#")]

            # 加载学生答案
            all_answers = self.homework_manager.load_all_answers()
            answer_key = f"{homework_id}_{student_id}"

            if answer_key not in all_answers:
                messagebox.showerror("错误", "答案不存在")
                return

            student_answers = all_answers[answer_key]["answers"]

            # 创建手动批改窗口
            grade_window = tk.Toplevel(self.root)
            grade_window.title(f"手动批改 - 作业 {homework_id} - 学生 {student_id}")
            grade_window.geometry("800x600")
            grade_window.transient(self.root)
            grade_window.grab_set()

            # 创建滚动区域
            main_frame = tk.Frame(grade_window)
            main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

            canvas = tk.Canvas(main_frame)
            scrollbar = ttk.Scrollbar(
                main_frame, orient="vertical", command=canvas.yview
            )
            scrollable_frame = tk.Frame(canvas)

            scrollable_frame.bind(
                "<Configure>",
                lambda e: canvas.configure(scrollregion=canvas.bbox("all")),
            )

            canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)

            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")

            # 存储批改结果
            grade_details = {}
            correct_count = 0

            # 创建题目和批改区域
            for i, problem in enumerate(problems):
                # 提取正确答案
                correct_answer = int(problem.split("=")[1].strip())

                # 获取学生答案
                student_answer = student_answers.get(str(i), "未作答")

                # 题目框架
                problem_frame = tk.Frame(
                    scrollable_frame, relief=tk.RAISED, borderwidth=1, padx=10, pady=10
                )
                problem_frame.pack(fill="x", pady=5)

                # 题目信息
                tk.Label(
                    problem_frame, text=f"第 {i + 1} 题:", font=("Arial", 12, "bold")
                ).grid(row=0, column=0, sticky="w")
                tk.Label(
                    problem_frame,
                    text=problem.split("=")[0] + " = ?",
                    font=("Arial", 12),
                ).grid(row=0, column=1, sticky="w", padx=5)

                # 答案信息
                answer_frame = tk.Frame(problem_frame)
                answer_frame.grid(
                    row=1, column=0, columnspan=3, sticky="w", padx=15, pady=5
                )

                tk.Label(answer_frame, text="学生答案:", font=("Arial", 10)).grid(
                    row=0, column=0, sticky="w"
                )
                tk.Label(
                    answer_frame, text=str(student_answer), font=("Arial", 10)
                ).grid(row=0, column=1, sticky="w", padx=5)

                tk.Label(answer_frame, text="正确答案:", font=("Arial", 10)).grid(
                    row=0, column=2, sticky="w", padx=10
                )
                tk.Label(
                    answer_frame, text=str(correct_answer), font=("Arial", 10)
                ).grid(row=0, column=3, sticky="w", padx=5)

                # 批改选项
                judge_frame = tk.Frame(problem_frame)
                judge_frame.grid(
                    row=2, column=0, columnspan=3, sticky="w", padx=15, pady=5
                )

                is_correct_var = tk.BooleanVar(value=False)
                grade_details[str(i)] = is_correct_var

                def on_correct_change(var, index):
                    nonlocal correct_count
                    if var.get():
                        correct_count += 1
                    else:
                        correct_count -= 1

                is_correct_var.trace(
                    "w",
                    lambda name, index, mode, var=is_correct_var: on_correct_change(
                        var, index
                    ),
                )

                tk.Radiobutton(
                    judge_frame, text="正确", variable=is_correct_var, value=True
                ).pack(side="left", padx=10)
                tk.Radiobutton(
                    judge_frame, text="错误", variable=is_correct_var, value=False
                ).pack(side="left", padx=10)

            # 提交按钮
            def submit_grades():
                nonlocal correct_count
                # 构建成绩数据
                grade_data = {
                    "score": correct_count,
                    "total": len(problems),
                    "correct_count": correct_count,
                    "percentage": (correct_count / len(problems)) * 100,
                    "details": {},
                    "grading_method": "manual",
                }

                # 填充详细信息
                for i, problem in enumerate(problems):
                    correct_answer = int(problem.split("=")[1].strip())
                    student_answer = student_answers.get(str(i), "未作答")
                    is_correct = grade_details[str(i)].get()

                    grade_data["details"][str(i)] = {
                        "problem": problem,
                        "student_answer": student_answer,
                        "correct_answer": correct_answer,
                        "is_correct": is_correct,
                        "teacher_judgment": True,
                    }

                # 保存成绩
                if self.homework_manager.save_grade(
                    homework_id, student_id, grade_data
                ):
                    messagebox.showinfo("完成", "批改完成并保存！")
                    grade_window.destroy()
                    self.teacher_grade_homework()  # 刷新列表
                else:
                    messagebox.showerror("错误", "保存成绩失败")

            submit_btn = tk.Button(
                scrollable_frame,
                text="提交批改结果",
                command=submit_grades,
                bg=self.colors["success"],
                fg="white",
                font=("Arial", 12, "bold"),
            )
            submit_btn.pack(pady=20)

        except Exception as e:
            messagebox.showerror("错误", f"手动批改失败: {e}")
            return

    def teacher_view_all_submissions(self):
        """查看所有提交"""
        all_answers = self.homework_manager.load_all_answers()

        # 清除内容区域
        for widget in self.teacher_content_frame.winfo_children():
            widget.destroy()

        tk.Label(
            self.teacher_content_frame, text="所有提交记录", font=("Arial", 18, "bold")
        ).pack(pady=20)

        if not all_answers:
            tk.Label(
                self.teacher_content_frame, text="暂无提交记录", font=("Arial", 14)
            ).pack(pady=50)
            return

        tk.Label(
            self.teacher_content_frame,
            text=f"共有 {len(all_answers)} 条提交记录",
            font=("Arial", 14),
        ).pack(pady=10)

        # 创建列表
        list_frame = tk.Frame(self.teacher_content_frame)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # 创建Treeview
        columns = ("作业ID", "学生ID", "提交时间", "题目数", "状态")
        tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=15)

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)

        # 添加滚动条
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)

        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # 添加数据
        for key, answers in all_answers.items():
            hw_id = f"{key.split('_')[0]}_{key.split('_')[1]}_{key.split('_')[2]}"
            student_id = key.split("_")[3]
            print(answers)
            submitted = answers.get("submitted_at", "未知")

            # 从作业定义中获取真实的题目数量
            homework = self.homework_manager.load_homework(hw_id)
            total_problems = homework.get("problem_count", 0) if homework else 0

            # 判断是否已批改
            all_grades = self.homework_manager.load_all_grades()
            grade_key = f"{hw_id}_{student_id}"
            status = "已批改" if grade_key in all_grades else "未批改"

            tree.insert(
                "",
                tk.END,
                values=(hw_id, student_id, submitted, total_problems, status),
            )

    def teacher_manage_operation_base(self):
        """老师管理题库"""
        # 清除内容区域
        for widget in self.teacher_content_frame.winfo_children():
            widget.destroy()

        tk.Label(
            self.teacher_content_frame, text="题库管理", font=("Arial", 18, "bold")
        ).pack(pady=20)

        # 获取题库信息
        operations = self.operation_base.get_operations()
        op_count = len(operations)

        # 显示题库信息
        info_frame = tk.Frame(
            self.teacher_content_frame, relief=tk.RIDGE, borderwidth=2
        )
        info_frame.pack(fill=tk.X, padx=20, pady=10)

        info_text = f"题库信息\n"
        info_text += f"题目总数: {op_count}\n"
        info_text += f"文件位置: operation_base.csv"

        tk.Label(info_frame, text=info_text, font=("Arial", 12), justify=tk.LEFT).pack(
            pady=10, padx=20
        )

        # 操作按钮
        button_frame = tk.Frame(self.teacher_content_frame)
        button_frame.pack(pady=20)

        def view_operation_base():
            self.view_operation_base_gui()

        def create_default_base():
            confirm = messagebox.askyesno(
                "确认", "确定要创建默认题库吗？\n这将生成50道加减法题目"
            )
            if confirm:
                self.operation_base.create_default_base()
                messagebox.showinfo("成功", "默认题库创建完成！")
                self.teacher_manage_operation_base()  # 刷新

        def add_new_operations():
            dialog = tk.Toplevel(self.root)
            dialog.title("添加新题目")
            dialog.geometry("300x200")
            dialog.transient(self.root)
            dialog.grab_set()

            tk.Label(dialog, text="添加新题目到题库", font=("Arial", 12, "bold")).pack(
                pady=20
            )

            tk.Label(dialog, text="添加题目数量:").pack(pady=5)

            count_var = tk.StringVar(value="10")
            tk.Spinbox(dialog, from_=1, to=100, textvariable=count_var, width=10).pack(
                pady=5
            )

            def add():
                try:
                    count = int(count_var.get())
                    self.operation_base.generate_new_operations(count)
                    self.operation_base.save_operations()
                    messagebox.showinfo("成功", f"成功添加 {count} 道新题目到题库")
                    dialog.destroy()
                    self.teacher_manage_operation_base()  # 刷新
                except Exception as e:
                    messagebox.showerror("错误", f"添加失败: {e}")

            tk.Button(
                dialog, text="添加", command=add, bg=self.colors["success"], fg="white"
            ).pack(pady=20)

        def save_operation_base():
            try:
                self.operation_base.save_operations()
                messagebox.showinfo("成功", "题库已保存到文件")
            except Exception as e:
                messagebox.showerror("错误", f"保存失败: {e}")

        tk.Button(
            button_frame,
            text="查看题库",
            command=view_operation_base,
            bg=self.colors["primary_light"],
            fg="white",
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            button_frame,
            text="创建默认题库",
            command=create_default_base,
            bg=self.colors["accent"],
            fg="white",
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            button_frame,
            text="添加新题目",
            command=add_new_operations,
            bg=self.colors["success"],
            fg="white",
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            button_frame,
            text="保存题库",
            command=save_operation_base,
            bg=self.colors["secondary_light"],
            fg="white",
        ).pack(side=tk.LEFT, padx=5)

    def view_operation_base_gui(self):
        """查看题库内容"""
        operations = self.operation_base.get_operations()

        dialog = tk.Toplevel(self.root)
        dialog.title("题库内容")
        dialog.geometry("800x600")

        tk.Label(
            dialog,
            text=f"题库内容（共 {len(operations)} 道题目）",
            font=("Arial", 14, "bold"),
        ).pack(pady=10)

        # 创建选项卡
        notebook = ttk.Notebook(dialog)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 所有题目选项卡
        tab_all = ttk.Frame(notebook)
        notebook.add(tab_all, text="所有题目")

        # 创建滚动文本框
        text_frame = tk.Frame(tab_all)
        text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        text_area = scrolledtext.ScrolledText(
            text_frame, width=90, height=25, font=("Courier", 10)
        )
        text_area.pack(fill=tk.BOTH, expand=True)

        for i, op in enumerate(operations, 1):
            if hasattr(op, "left_operand") and hasattr(op, "right_operand"):
                result = op.calculate()
                if isinstance(op, AdditionOperation):
                    text_area.insert(
                        tk.END,
                        f"{i:3d}. {op.left_operand:2d} + {op.right_operand:2d} = {result:3d}\n",
                    )
                else:
                    text_area.insert(
                        tk.END,
                        f"{i:3d}. {op.left_operand:2d} - {op.right_operand:2d} = {result:3d}\n",
                    )

        text_area.config(state="disabled")

        # 统计信息选项卡
        tab_stats = ttk.Frame(notebook)
        notebook.add(tab_stats, text="统计信息")

        # 统计加法、减法题目数量
        addition_count = sum(
            1 for op in operations if isinstance(op, AdditionOperation)
        )
        subtraction_count = sum(
            1 for op in operations if isinstance(op, SubtractionOperation)
        )

        stats_text = f"题目类型统计:\n"
        stats_text += f"加法题目: {addition_count} 道 ({addition_count / len(operations) * 100:.1f}%)\n"
        stats_text += f"减法题目: {subtraction_count} 道 ({subtraction_count / len(operations) * 100:.1f}%)\n"
        stats_text += f"题目总数: {len(operations)} 道\n\n"

        # 操作数范围统计
        operands = []
        for op in operations:
            if hasattr(op, "left_operand"):
                operands.append(op.left_operand)
            if hasattr(op, "right_operand"):
                operands.append(op.right_operand)

        if operands:
            min_operand = min(operands)
            max_operand = max(operands)
            avg_operand = sum(operands) / len(operands)

            stats_text += f"操作数范围: {min_operand} ~ {max_operand}\n"
            stats_text += f"平均操作数: {avg_operand:.1f}\n"

        tk.Label(tab_stats, text=stats_text, font=("Arial", 12), justify=tk.LEFT).pack(
            pady=50, padx=50
        )

    def teacher_view_statistics(self):
        """老师查看成绩统计"""
        # 清除内容区域
        for widget in self.teacher_content_frame.winfo_children():
            widget.destroy()

        tk.Label(
            self.teacher_content_frame, text="成绩统计", font=("Arial", 18, "bold")
        ).pack(pady=20)

        # 获取所有答案和作业
        all_answers = self.homework_manager.load_all_answers()
        all_homework = self.homework_manager.load_all_homework()
        all_grades = self.homework_manager.load_all_grades()

        # 计算统计信息
        total_submissions = len(all_answers)
        total_students = len(
            set(key.split("_")[1] for key in all_answers.keys() if "_" in key)
        )
        total_homework = len(all_homework)

        # 显示统计卡片
        cards_frame = tk.Frame(self.teacher_content_frame)
        cards_frame.pack(pady=20, fill=tk.X, padx=20)

        cards = [
            ("作业总数", str(total_homework), self.colors["primary"]),
            ("提交总数", str(total_submissions), self.colors["secondary"]),
            ("学生总数", str(total_students), self.colors["accent"]),
            (
                "待批改",
                str(len(self.homework_manager.get_ungraded_answers_list())),
                self.colors["warning"],
            ),
        ]

        # 根据屏幕宽度动态调整列数
        screen_width = self.teacher_content_frame.winfo_screenwidth()
        if screen_width < 800:
            cols = 2  # 小屏幕显示2列
        elif screen_width < 1200:
            cols = 3  # 中等屏幕显示3列
        else:
            cols = 4  # 大屏幕显示4列

        for i, (title, value, color) in enumerate(cards):
            card = tk.Frame(cards_frame, relief=tk.RAISED, borderwidth=2, bg=color)
            card.grid(row=i // cols, column=i % cols, padx=10, pady=10, sticky="nsew")

            # 设置列权重，使卡片在窗口调整大小时能够自适应
            cards_frame.grid_columnconfigure(i % cols, weight=1)

            title_label = tk.Label(
                card, text=title, font=("Arial", 10), bg=color, fg="white"
            )
            title_label.pack(pady=(10, 5))
            value_label = tk.Label(
                card, text=value, font=("Arial", 24, "bold"), bg=color, fg="white"
            )
            value_label.pack(pady=(5, 10))
            # 移除固定尺寸限制，使卡片能够自适应内容和屏幕尺寸

        # 详细统计
        detail_frame = tk.Frame(self.teacher_content_frame)
        detail_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # 创建Treeview显示详细数据
        columns = ("作业ID", "提交人数", "平均分", "最高分", "最低分")
        tree = ttk.Treeview(detail_frame, columns=columns, show="headings", height=10)

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)

        # 添加滚动条
        scrollbar = ttk.Scrollbar(detail_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)

        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # 这里需要从成绩文件中读取成绩数据
        # 由于时间关系，我们先显示占位数据
        for hw_id in list(all_homework.keys())[:10]:  # 只显示前10个作业
            updateNum = 0
            ALLScore = 0
            MaxSocre = 0
            MinSocre = 100
            for key, value in all_grades.items():
                if value["homework_id"] == hw_id:
                    updateNum += 1
                    ALLScore += value["grade_data"]["percentage"]
                    MaxSocre = max(MaxSocre, value["grade_data"]["percentage"])
                    MinSocre = min(MinSocre, value["grade_data"]["percentage"])

            tree.insert(
                "",
                tk.END,
                values=(hw_id, updateNum, ALLScore / updateNum, MaxSocre, MinSocre),
            )

        tk.Label(
            self.teacher_content_frame,
            text="注：需要成绩数据文件来计算详细统计",
            font=("Arial", 10),
            fg="gray",
        ).pack(pady=10)

    def teacher_export_data(self):
        """老师导出数据"""
        dialog = tk.Toplevel(self.root)
        dialog.title("导出数据")
        dialog.geometry("400x400")
        dialog.transient(self.root)
        dialog.grab_set()

        tk.Label(dialog, text="选择要导出的数据类型", font=("Arial", 14, "bold")).pack(
            pady=20
        )

        def export_homework():
            file_path = filedialog.asksaveasfilename(
                defaultextension=".json",
                filetypes=[("JSON文件", "*.json"), ("所有文件", "*.*")],
                initialfile="homework_data.json",
            )
            if file_path:
                all_homework = self.homework_manager.load_all_homework()
                with open(file_path, "w", encoding="utf-8") as f:
                    json.dump(all_homework, f, ensure_ascii=False, indent=2)
                messagebox.showinfo("成功", f"作业数据已导出到:\n{file_path}")

        def export_answers():
            file_path = filedialog.asksaveasfilename(
                defaultextension=".json",
                filetypes=[("JSON文件", "*.json"), ("所有文件", "*.*")],
                initialfile="answers_data.json",
            )
            if file_path:
                all_answers = self.homework_manager.load_all_answers()
                with open(file_path, "w", encoding="utf-8") as f:
                    json.dump(all_answers, f, ensure_ascii=False, indent=2)
                messagebox.showinfo("成功", f"答案数据已导出到:\n{file_path}")

        def export_operation_base():
            # 复制题库文件
            source_file = "sec/operation_base.csv"
            if os.path.exists(source_file):
                file_path = filedialog.asksaveasfilename(
                    defaultextension=".csv",
                    filetypes=[("CSV文件", "*.csv"), ("所有文件", "*.*")],
                    initialfile="operation_base.csv",
                )
                if file_path:
                    import shutil

                    shutil.copy2(source_file, file_path)
                    messagebox.showinfo("成功", f"题库文件已导出到:\n{file_path}")
            else:
                messagebox.showwarning("警告", "题库文件不存在")

        tk.Button(
            dialog,
            text="导出所有作业数据（JSON）",
            command=export_homework,
            width=30,
            height=2,
        ).pack(pady=10)

        tk.Button(
            dialog,
            text="导出所有答案数据（JSON）",
            command=export_answers,
            width=30,
            height=2,
        ).pack(pady=10)

        tk.Button(
            dialog,
            text="导出题库文件（CSV）",
            command=export_operation_base,
            width=30,
            height=2,
        ).pack(pady=10)

        tk.Button(
            dialog,
            text="导出统计报告（TXT）",
            command=self.export_statistics_report,
            width=30,
            height=2,
        ).pack(pady=10)

    def export_statistics_report(self):
        """导出统计报告"""
        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("文本文件", "*.txt"), ("所有文件", "*.*")],
            initialfile="statistics_report.txt",
        )
        if not file_path:
            return

        try:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write("算术练习系统统计报告\n")
                f.write("=" * 50 + "\n")
                f.write(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")

                # 作业统计
                all_homework = self.homework_manager.load_all_homework()
                f.write(f"1. 作业统计:\n")
                f.write(f"   作业总数: {len(all_homework)}\n")

                for hw_id, hw_data in all_homework.items():
                    problems = hw_data.get("problems", [])
                    actual_problems = [p for p in problems if not p.startswith("#")]
                    f.write(
                        f"   - {hw_id}: {len(actual_problems)}道题目, 截止时间: {hw_data.get('deadline', '无')}\n"
                    )

                # 答案统计
                all_answers = self.homework_manager.load_all_answers()
                f.write(f"\n2. 提交统计:\n")
                f.write(f"   提交总数: {len(all_answers)}\n")

                # 学生统计
                students = set()
                for key in all_answers.keys():
                    parts = key.split("_")
                    if len(parts) >= 2:
                        students.add(parts[1])

                f.write(f"   学生总数: {len(students)}\n")

                # 题库统计
                operations = self.operation_base.get_operations()
                addition_count = sum(
                    1 for op in operations if isinstance(op, AdditionOperation)
                )
                subtraction_count = sum(
                    1 for op in operations if isinstance(op, SubtractionOperation)
                )

                f.write(f"\n3. 题库统计:\n")
                f.write(f"   题目总数: {len(operations)}\n")
                f.write(f"   加法题目: {addition_count}\n")
                f.write(f"   减法题目: {subtraction_count}\n")

            messagebox.showinfo("成功", f"统计报告已导出到:\n{file_path}")

        except Exception as e:
            messagebox.showerror("错误", f"导出失败: {e}")

    def teacher_system_settings(self):
        """系统设置"""
        dialog = tk.Toplevel(self.root)
        dialog.title("系统设置")
        dialog.geometry("400x500")
        dialog.transient(self.root)
        dialog.grab_set()

        tk.Label(dialog, text="系统设置", font=("Arial", 16, "bold")).pack(pady=20)

        # 题目生成设置
        settings_frame = tk.Frame(dialog)
        settings_frame.pack(pady=10, padx=20)

        tk.Label(settings_frame, text="题目生成设置", font=("Arial", 12, "bold")).grid(
            row=0, column=0, columnspan=2, pady=10, sticky=tk.W
        )

        tk.Label(settings_frame, text="操作数范围:").grid(
            row=1, column=0, sticky=tk.W, pady=5
        )
        tk.Label(settings_frame, text="0 - 100").grid(
            row=1, column=1, sticky=tk.W, pady=5
        )

        tk.Label(settings_frame, text="默认题目数量:").grid(
            row=2, column=0, sticky=tk.W, pady=5
        )
        default_count = tk.StringVar(value="20")
        tk.Entry(settings_frame, textvariable=default_count, width=10).grid(
            row=2, column=1, sticky=tk.W, pady=5
        )

        # 数据管理
        tk.Label(settings_frame, text="数据管理", font=("Arial", 12, "bold")).grid(
            row=3, column=0, columnspan=2, pady=(20, 10), sticky=tk.W
        )

        def clear_problem_history():
            confirm = messagebox.askyesno("确认", "确定要清空题目生成历史记录吗？")
            if confirm:
                self.problem_manager.clear_history()
                messagebox.showinfo("成功", "题目生成历史已清空")

        def reset_system():
            confirm = messagebox.askyesno(
                "确认", "确定要重置系统吗？\n这将删除所有作业、答案和成绩数据！"
            )
            if confirm:
                # 这里需要实现重置逻辑
                messagebox.showinfo("提示", "重置功能正在开发中")

        tk.Button(
            settings_frame, text="清空题目历史", command=clear_problem_history
        ).grid(row=4, column=0, columnspan=2, pady=5)

        tk.Button(
            settings_frame,
            text="重置系统数据",
            command=reset_system,
            bg=self.colors["danger"],
            fg="white",
        ).grid(row=5, column=0, columnspan=2, pady=10)

        # 保存设置
        def save_settings():
            # 这里可以保存设置到文件
            messagebox.showinfo("成功", "设置已保存")
            dialog.destroy()

        tk.Button(
            dialog,
            text="保存设置",
            command=save_settings,
            bg=self.colors["success"],
            fg="white",
        ).pack(pady=20)

    def create_student_dashboard(self):
        """创建学生控制面板"""
        # 清除现有内容
        for widget in self.root.winfo_children():
            widget.destroy()

        # 创建顶部菜单栏
        menu_bar = tk.Frame(self.root, bg=self.colors["secondary"], height=60)
        menu_bar.pack(fill=tk.X)
        menu_bar.pack_propagate(False)

        # 标题和用户信息
        title_label = tk.Label(
            menu_bar,
            text=f"学生工作台 - 学号: {self.current_student_id}",
            font=("Arial", 18, "bold"),
            bg=self.colors["secondary"],
            fg="white",
        )
        title_label.pack(side=tk.LEFT, padx=20)

        # 返回按钮
        back_btn = tk.Button(
            menu_bar,
            text="返回主菜单",
            command=self.create_main_interface,
            bg=self.colors["warning"],
            fg="white",
            cursor="hand2",
        )
        back_btn.pack(side=tk.RIGHT, padx=20)

        # 创建主内容区域
        main_container = tk.PanedWindow(self.root, orient=tk.HORIZONTAL, sashwidth=5)
        main_container.pack(fill=tk.BOTH, expand=True)

        # 左侧功能菜单
        left_frame = tk.Frame(main_container, bg=self.colors["light"], width=200)
        main_container.add(left_frame)

        # 功能按钮
        functions = [
            ("📚 完成作业", self.student_do_homework_gui),
            ("✏️ 自主练习", self.student_self_practice_gui),
            ("📊 查看成绩", self.student_view_grades_gui),
            ("📋 待完成作业", self.student_view_available_homework),
            ("📈 练习统计", self.student_practice_statistics),
            ("📤 导出成绩", self.student_export_grades),
            ("🔄 重新登录", self.change_student_id),
            ("⚙️ 个人设置", self.student_settings),
        ]

        for text, command in functions:
            btn = tk.Button(
                left_frame,
                text=text,
                font=("Arial", 12),
                anchor=tk.W,
                command=command,
                bg=self.colors["light"],
                cursor="hand2",
                relief=tk.FLAT,
            )
            btn.pack(fill=tk.X, pady=2, padx=5)
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg="#E0E0E0"))
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg=self.colors["light"]))

        # 右侧内容区域
        self.student_content_frame = tk.Frame(main_container, bg="white")
        main_container.add(self.student_content_frame)

        # 显示欢迎信息
        self.show_student_welcome()

    def show_student_welcome(self):
        """显示学生欢迎信息"""
        for widget in self.student_content_frame.winfo_children():
            widget.destroy()

        tk.Label(
            self.student_content_frame,
            text="欢迎使用算术练习系统",
            font=("Arial", 24, "bold"),
            bg="white",
        ).pack(pady=50)

        # 显示学生信息
        info_frame = tk.Frame(self.student_content_frame, bg="white")
        info_frame.pack(pady=20)

        tk.Label(
            info_frame,
            text=f"👤 学生: {self.current_student_id}",
            font=("Arial", 16),
            bg="white",
        ).pack(pady=5)

        # 获取待完成作业数量
        available = self.homework_manager.get_available_homework_list()
        available_count = len(available) if available else 0

        tk.Label(
            info_frame,
            text=f"📋 待完成作业: {available_count} 个",
            font=("Arial", 14),
            bg="white",
        ).pack(pady=5)

        # 快速操作按钮
        quick_frame = tk.Frame(self.student_content_frame, bg="white")
        quick_frame.pack(pady=30)

        quick_actions = [
            ("开始做作业", self.student_do_homework_gui),
            ("自主练习", self.student_self_practice_gui),
            ("查看我的成绩", self.student_view_grades_gui),
        ]

        for text, command in quick_actions:
            btn = tk.Button(
                quick_frame,
                text=text,
                font=("Arial", 12),
                width=15,
                command=command,
                bg=self.colors["secondary_light"],
                fg="white",
                cursor="hand2",
            )
            btn.pack(side=tk.LEFT, padx=10)

    def student_do_homework_gui(self):
        """学生完成作业（GUI版本）"""
        # 获取可用作业
        available = self.homework_manager.get_available_homework_list()

        if not available:
            # 清除内容区域
            for widget in self.student_content_frame.winfo_children():
                widget.destroy()

            tk.Label(
                self.student_content_frame,
                text="暂无待完成的作业",
                font=("Arial", 18, "bold"),
            ).pack(pady=50)

            tk.Button(
                self.student_content_frame,
                text="开始自主练习",
                command=self.student_self_practice_gui,
                bg=self.colors["secondary_light"],
                fg="white",
            ).pack(pady=10)
            return

        # 清除内容区域
        for widget in self.student_content_frame.winfo_children():
            widget.destroy()

        # 返回按钮
        back_frame = tk.Frame(self.student_content_frame)
        back_frame.pack(fill=tk.X, padx=10, pady=10)

        tk.Button(
            back_frame,
            text="← 返回",
            command=self.show_student_welcome,
            bg=self.colors["secondary_light"],
            fg="white",
        ).pack(anchor=tk.W)

        tk.Label(
            self.student_content_frame,
            text="选择要完成的作业",
            font=("Arial", 18, "bold"),
        ).pack(pady=20)

        # 创建作业列表
        list_frame = tk.Frame(self.student_content_frame)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # 创建Treeview
        columns = ("作业ID", "题目数量", "截止时间")
        tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=10)

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=150)

        # 添加滚动条
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)

        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # 添加数据
        self.available_homework_list = []
        all_answers = self.homework_manager.load_all_answers()
        for hw in available:
            hw_id = hw.get("id", "")
            if f"{hw_id}_{self.current_student_id}" in all_answers:
                continue
            problem_count = hw.get("problem_count", 0)
            deadline = hw.get("deadline", "无")

            tree.insert("", tk.END, values=(hw_id, problem_count, deadline))
            self.available_homework_list.append(hw)

        def start_homework():
            selection = tree.selection()
            if not selection:
                messagebox.showwarning("提示", "请选择一个作业")
                return

            item = tree.item(selection[0])
            hw_id = item["values"][0]

            # 加载作业
            hw_data = self.homework_manager.load_homework(hw_id)
            if not hw_data:
                messagebox.showerror("错误", "作业不存在")
                return
            elif hw_data.get("deadline") < datetime.now().strftime("%Y-%m-%d %H:%M:%S"):
                messagebox.showwarning("提示", "作业已截止")
                return
            # 开始完成作业
            self.start_doing_homework(hw_id, hw_data)

        tk.Button(
            self.student_content_frame,
            text="开始完成选中作业",
            command=start_homework,
            bg=self.colors["success"],
            fg="white",
        ).pack(pady=20)

    def start_doing_homework(self, homework_id, homework_data):
        """开始完成作业"""
        # 提取题目（过滤掉作业名称行）
        problems = [
            p for p in homework_data.get("problems", []) if not p.startswith("#")
        ]

        # 清除内容区域
        for widget in self.student_content_frame.winfo_children():
            widget.destroy()

        # 作业信息
        info_frame = tk.Frame(
            self.student_content_frame, relief=tk.RIDGE, borderwidth=2
        )
        info_frame.pack(fill=tk.X, padx=20, pady=10)

        # 提取作业名称
        homework_name = "未命名作业"
        for p in homework_data.get("problems", []):
            if p.startswith("#"):
                homework_name = p[1:].strip()
                break

        info_text = f"作业: {homework_name}\n"
        info_text += f"作业ID: {homework_id}\n"
        info_text += f"截止时间: {homework_data.get('deadline', '无')}\n"
        info_text += f"题目数量: {len(problems)}"

        tk.Label(info_frame, text=info_text, font=("Arial", 12), justify=tk.LEFT).pack(
            pady=10, padx=20, anchor=tk.W
        )

        # 创建答题区域
        answer_frame = tk.Frame(self.student_content_frame)
        answer_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # 使用Canvas实现滚动
        canvas = tk.Canvas(answer_frame, bg="white")
        scrollbar = tk.Scrollbar(answer_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="white")

        scrollable_frame.bind(
            "<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        # 存储答案输入框
        self.answer_entries = []

        # 创建题目和答案输入框
        for i, problem in enumerate(problems):
            # 提取题目文本（去掉答案部分）
            if "=" in problem:
                question_part = problem.split("=")[0] + "="
            else:
                question_part = problem

            # 题目框架
            problem_frame = tk.Frame(scrollable_frame, bg="white")
            problem_frame.pack(fill=tk.X, pady=10, padx=20)

            # 题目编号和文本
            tk.Label(
                problem_frame, text=f"{i + 1}.", font=("Arial", 12, "bold"), bg="white"
            ).pack(side=tk.LEFT, padx=(0, 10))

            tk.Label(
                problem_frame, text=question_part, font=("Courier", 14), bg="white"
            ).pack(side=tk.LEFT)

            # 答案输入框
            answer_var = tk.StringVar()
            entry = tk.Entry(
                problem_frame, textvariable=answer_var, width=10, font=("Arial", 12)
            )
            entry.pack(side=tk.LEFT, padx=(20, 0))

            self.answer_entries.append((i, answer_var))

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # 提交按钮
        button_frame = tk.Frame(self.student_content_frame)
        button_frame.pack(pady=20)

        def submit_answers():
            # 收集答案
            answers = {}
            all_empty = True

            for i, (index, var) in enumerate(self.answer_entries):
                answer = var.get().strip()
                if answer:
                    answers[str(index)] = answer
                    all_empty = False

            if all_empty:
                messagebox.showwarning("警告", "请至少完成一道题目")
                return

            # 确认提交
            confirm = messagebox.askyesno(
                "确认",
                f"确定要提交作业吗？\n已完成 {len(answers)}/{len(problems)} 道题目",
            )
            if not confirm:
                return

            # 保存答案
            try:
                if self.homework_manager.save_answers(
                    homework_id, answers, self.current_student_id
                ):
                    messagebox.showinfo("成功", "作业提交成功！")
                    # 返回学生主界面
                    self.show_student_welcome()
                else:
                    messagebox.showerror("错误", "提交失败")
            except Exception as e:
                messagebox.showerror("错误", f"提交失败: {e}")

        def save_draft():
            # 保存草稿（临时保存答案）
            messagebox.showinfo("提示", "草稿保存功能正在开发中")

        tk.Button(
            button_frame,
            text="保存草稿",
            command=save_draft,
            bg=self.colors["accent"],
            fg="white",
        ).pack(side=tk.LEFT, padx=10)

        tk.Button(
            button_frame,
            text="提交作业",
            command=submit_answers,
            bg=self.colors["success"],
            fg="white",
        ).pack(side=tk.LEFT, padx=10)

    def student_self_practice_gui(self):
        """学生自主练习（GUI版本）"""
        # 清除内容区域
        for widget in self.student_content_frame.winfo_children():
            widget.destroy()

        # 返回按钮
        back_frame = tk.Frame(self.student_content_frame)
        back_frame.pack(fill=tk.X, padx=10, pady=10)

        tk.Button(
            back_frame,
            text="← 返回",
            command=self.show_student_welcome,
            bg=self.colors["secondary_light"],
            fg="white",
        ).pack(anchor=tk.W)

        tk.Label(
            self.student_content_frame, text="自主练习设置", font=("Arial", 18, "bold")
        ).pack(pady=20)

        # 练习设置框架
        settings_frame = tk.Frame(self.student_content_frame)
        settings_frame.pack(pady=20, padx=50)

        # 题目类型
        tk.Label(settings_frame, text="题目类型:", font=("Arial", 12)).grid(
            row=0, column=0, sticky=tk.W, pady=10
        )

        self.practice_type_var = tk.StringVar(value="mixed")

        type_frame = tk.Frame(settings_frame)
        type_frame.grid(row=0, column=1, sticky=tk.W, pady=10)

        tk.Radiobutton(
            type_frame, text="加减混合", variable=self.practice_type_var, value="mixed"
        ).pack(side=tk.LEFT, padx=5)
        tk.Radiobutton(
            type_frame, text="加法", variable=self.practice_type_var, value="addition"
        ).pack(side=tk.LEFT, padx=5)
        tk.Radiobutton(
            type_frame,
            text="减法",
            variable=self.practice_type_var,
            value="subtraction",
        ).pack(side=tk.LEFT, padx=5)

        # 题目数量
        tk.Label(settings_frame, text="题目数量:", font=("Arial", 12)).grid(
            row=1, column=0, sticky=tk.W, pady=10
        )

        self.practice_count_var = tk.StringVar(value="10")
        tk.Spinbox(
            settings_frame,
            from_=1,
            to=100,
            textvariable=self.practice_count_var,
            width=10,
        ).grid(row=1, column=1, sticky=tk.W, pady=10)

        # 是否计时
        tk.Label(settings_frame, text="计时练习:", font=("Arial", 12)).grid(
            row=2, column=0, sticky=tk.W, pady=10
        )

        self.timer_var = tk.BooleanVar(value=True)
        tk.Checkbutton(settings_frame, variable=self.timer_var).grid(
            row=2, column=1, sticky=tk.W, pady=10
        )

        # 开始练习按钮
        def start_practice():
            try:
                count = int(self.practice_count_var.get())
                ptype = self.practice_type_var.get()
                use_timer = self.timer_var.get()

                # 生成题目
                if ptype == "addition":
                    problems = generate_addition_problems(count)
                elif ptype == "subtraction":
                    problems = generate_subtraction_problems(count)
                else:
                    problems = generate_mixed_problems(count)

                # 开始练习
                self.start_practice_session(problems, use_timer)

            except Exception as e:
                messagebox.showerror("错误", f"生成题目失败: {e}")

        tk.Button(
            self.student_content_frame,
            text="开始练习",
            command=start_practice,
            bg=self.colors["success"],
            fg="white",
            font=("Arial", 14),
            width=15,
        ).pack(pady=30)

    def start_practice_session(self, problems, use_timer=False):
        """开始练习会话"""
        self.current_problems = problems

        # 清除内容区域
        for widget in self.student_content_frame.winfo_children():
            widget.destroy()

        # 练习信息
        info_frame = tk.Frame(
            self.student_content_frame, relief=tk.RIDGE, borderwidth=2
        )
        info_frame.pack(fill=tk.X, padx=20, pady=10)

        info_text = f"自主练习\n"
        info_text += f"题目数量: {len(problems)}\n"

        if use_timer:
            info_text += "计时模式: 开启"
            self.timer_running = True
            self.start_time = time.time()
        else:
            info_text += "计时模式: 关闭"
            self.timer_running = False

        tk.Label(info_frame, text=info_text, font=("Arial", 12), justify=tk.LEFT).pack(
            pady=10, padx=20, anchor=tk.W
        )

        # 计时器显示
        self.timer_label = None
        if use_timer:
            timer_frame = tk.Frame(self.student_content_frame)
            timer_frame.pack(pady=10)

            self.timer_label = tk.Label(
                timer_frame,
                text="时间: 00:00",
                font=("Arial", 14, "bold"),
                fg=self.colors["secondary"],
            )
            self.timer_label.pack()

            # 启动计时器线程
            self.update_timer()

        # 创建答题区域
        self.create_practice_answer_area(problems)

    def update_timer(self):
        """更新计时器显示"""
        if self.timer_running and self.timer_label:
            try:
                # 检查组件是否仍然存在
                if self.timer_label.winfo_exists():
                    elapsed = int(time.time() - self.start_time)
                    minutes = elapsed // 60
                    seconds = elapsed % 60
                    self.timer_label.config(text=f"时间: {minutes:02d}:{seconds:02d}")
                    self.root.after(1000, self.update_timer)
                else:
                    # 组件已被销毁，停止计时器
                    self.timer_running = False
            except (AttributeError, tk.TclError):
                # 组件不存在或已被销毁，停止计时器
                self.timer_running = False

    def create_practice_answer_area(self, problems):
        """创建练习答题区域"""
        answer_frame = tk.Frame(self.student_content_frame)
        answer_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # 使用Canvas实现滚动
        canvas = tk.Canvas(answer_frame, bg="white")
        scrollbar = tk.Scrollbar(answer_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="white")

        scrollable_frame.bind(
            "<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        # 存储答案输入框
        self.practice_answer_entries = []

        # 创建题目和答案输入框
        for i, problem in enumerate(problems):
            # 提取题目文本（去掉答案部分）
            if "=" in problem:
                question_part = problem.split("=")[0] + "="
            else:
                question_part = problem

            # 题目框架
            problem_frame = tk.Frame(scrollable_frame, bg="white")
            problem_frame.pack(fill=tk.X, pady=10, padx=20)

            # 题目编号和文本
            tk.Label(
                problem_frame, text=f"{i + 1}.", font=("Arial", 12, "bold"), bg="white"
            ).pack(side=tk.LEFT, padx=(0, 10))

            tk.Label(
                problem_frame, text=question_part, font=("Courier", 14), bg="white"
            ).pack(side=tk.LEFT)

            # 答案输入框
            answer_var = tk.StringVar()
            entry = tk.Entry(
                problem_frame, textvariable=answer_var, width=10, font=("Arial", 12)
            )
            entry.pack(side=tk.LEFT, padx=(20, 0))

            self.practice_answer_entries.append((i, answer_var))

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # 提交按钮
        button_frame = tk.Frame(self.student_content_frame)
        button_frame.pack(pady=20)

        def submit_practice():
            # 停止计时器
            if self.timer_running:
                self.timer_running = False
                elapsed = int(time.time() - self.start_time)
                minutes = elapsed // 60
                seconds = elapsed % 60
            else:
                elapsed = 0

            # 收集答案
            answers = {}
            for i, (index, var) in enumerate(self.practice_answer_entries):
                answer = var.get().strip()
                if answer:
                    answers[str(index)] = answer

            if not answers:
                messagebox.showwarning("警告", "请至少完成一道题目")
                return

            # 自动批改
            grade_data = auto_grade_answers(self.current_problems, answers)

            # 保存练习记录
            try:
                # 保存练习记录
                # 计算正确和错误的题目数量
                details = grade_data.get("details", {})
                correct_count = 0
                wrong_count = 0

                if isinstance(details, dict):
                    for key in details.keys():
                        detail = details[key]
                        if isinstance(detail, dict):
                            if detail.get("is_correct", False):
                                correct_count += 1
                            else:
                                wrong_count += 1
                elif isinstance(details, list):
                    for detail in details:
                        if isinstance(detail, dict):
                            if detail.get("is_correct", False):
                                correct_count += 1
                            else:
                                wrong_count += 1

                practice_data = {
                    "practice_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "practice_type": self.practice_type_var.get(),
                    "total_problems": len(self.current_problems),
                    "correct_count": correct_count,
                    "wrong_count": wrong_count,
                    "score": grade_data.get("score", 0),
                    "total_score": grade_data.get(
                        "total_score", len(self.current_problems)
                    ),
                    "accuracy": (
                        grade_data.get("score", 0) / grade_data.get("total_score", 1)
                    )
                    * 100,
                    "time_spent": elapsed,  # 秒
                    "problems": details,
                }
                self.homework_manager.save_practice_record(
                    self.current_student_id, practice_data
                )
            except Exception as e:
                print(f"保存练习记录失败: {e}")

            # 显示结果
            self.show_practice_result(grade_data)

        tk.Button(
            button_frame,
            text="提交练习",
            command=submit_practice,
            bg=self.colors["success"],
            fg="white",
        ).pack()

    def show_practice_result(self, grade_data):
        """显示练习结果"""
        # 清除内容区域
        for widget in self.student_content_frame.winfo_children():
            widget.destroy()

        # 结果信息
        score = grade_data.get("score", 0)
        total = grade_data.get("total_score", len(self.current_problems))
        accuracy = score / total * 100 if total > 0 else 0

        # 创建主框架，使用网格布局实现响应式设计
        result_frame = tk.Frame(self.student_content_frame)
        result_frame.pack(pady=20, fill=tk.BOTH, expand=True)

        tk.Label(result_frame, text="练习结果", font=("Arial", 24, "bold")).grid(
            row=0, column=0, columnspan=2, pady=20, sticky="nsew"
        )

        # 成绩显示
        grade_frame = tk.Frame(result_frame)
        grade_frame.grid(row=1, column=0, columnspan=2, pady=20, sticky="nsew")

        # 使用网格布局使成绩显示更加紧凑和响应式
        score_label = tk.Label(
            grade_frame,
            text=f"得分: {score}/{total}",
            font=("Arial", 36, "bold"),
            fg=self.colors["success"] if accuracy >= 60 else self.colors["danger"],
        )
        score_label.pack(pady=(0, 10))

        accuracy_label = tk.Label(
            grade_frame, text=f"正确率: {accuracy:.1f}%", font=("Arial", 18)
        )
        accuracy_label.pack(pady=(0, 5))

        # 计算并显示总正确数和总错误数
        correct_count = score
        wrong_count = total - score
        counts_label = tk.Label(
            grade_frame,
            text=f"正确: {correct_count} 题 | 错误: {wrong_count} 题",
            font=("Arial", 14),
        )
        counts_label.pack(pady=(0, 10))

        if self.timer_running:
            elapsed = int(time.time() - self.start_time)
            minutes = elapsed // 60
            seconds = elapsed % 60
            tk.Label(
                grade_frame,
                text=f"用时: {minutes:02d}:{seconds:02d}",
                font=("Arial", 14),
            ).pack(pady=10)

        # 显示详细结果
        details_frame = tk.Frame(self.student_content_frame)
        details_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # 添加详细结果标题
        tk.Label(details_frame, text="详细结果", font=("Arial", 16, "bold")).pack(
            anchor="w", pady=(0, 10)
        )

        # 创建滚动容器
        scrollable_frame = tk.Frame(details_frame)
        scrollable_frame.pack(fill=tk.BOTH, expand=True)

        # 创建Treeview显示每题结果
        columns = ("题目", "你的答案", "正确答案", "结果")
        tree = ttk.Treeview(
            scrollable_frame, columns=columns, show="headings", height=15
        )

        # 根据屏幕宽度动态调整列宽
        screen_width = self.student_content_frame.winfo_screenwidth()
        if screen_width < 800:
            # 小屏幕下使用较小的列宽
            tree.column("题目", width=150, minwidth=100, stretch=True)
            tree.column("你的答案", width=80, minwidth=60, stretch=True)
            tree.column("正确答案", width=80, minwidth=60, stretch=True)
            tree.column("结果", width=50, minwidth=40, stretch=True)
        elif screen_width < 1200:
            # 中等屏幕下使用适中的列宽
            tree.column("题目", width=200, minwidth=150, stretch=True)
            tree.column("你的答案", width=100, minwidth=80, stretch=True)
            tree.column("正确答案", width=100, minwidth=80, stretch=True)
            tree.column("结果", width=60, minwidth=50, stretch=True)
        else:
            # 大屏幕下使用标准列宽
            tree.column("题目", width=250, minwidth=200, stretch=True)
            tree.column("你的答案", width=120, minwidth=100, stretch=True)
            tree.column("正确答案", width=120, minwidth=100, stretch=True)
            tree.column("结果", width=70, minwidth=60, stretch=True)

        for col in columns:
            tree.heading(col, text=col)

        # 添加水平和垂直滚动条
        v_scrollbar = ttk.Scrollbar(
            scrollable_frame, orient=tk.VERTICAL, command=tree.yview
        )
        h_scrollbar = ttk.Scrollbar(
            scrollable_frame, orient=tk.HORIZONTAL, command=tree.xview
        )
        tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)

        # 使用网格布局确保滚动条正确显示
        tree.grid(row=0, column=0, sticky="nsew")
        v_scrollbar.grid(row=0, column=1, sticky="ns")
        h_scrollbar.grid(row=1, column=0, sticky="ew")

        # 设置网格权重，使Treeview能够自适应窗口大小
        scrollable_frame.grid_rowconfigure(0, weight=1)
        scrollable_frame.grid_columnconfigure(0, weight=1)

        # 添加数据
        details = grade_data.get("details", {})
        # 如果details是字典（如auto_grade_answers返回的格式）
        if isinstance(details, dict):
            for key in sorted(details.keys()):
                detail = details[key]
                problem = detail.get("problem", "")
                student_answer = detail.get("student_answer", "未回答")
                correct_answer = detail.get("correct_answer", "")
                is_correct = detail.get("is_correct", False)

                result = "✓" if is_correct else "✗"
                # 根据结果设置行颜色
                tag = "correct" if is_correct else "wrong"
                tree.insert(
                    "",
                    tk.END,
                    values=(problem, student_answer, correct_answer, result),
                    tags=(tag,),
                )
        # 如果details是列表（兼容其他可能的格式）
        else:
            for detail in details:
                problem = detail.get("problem", "") if isinstance(detail, dict) else ""
                student_answer = (
                    detail.get("student_answer", "未回答")
                    if isinstance(detail, dict)
                    else "未回答"
                )
                correct_answer = (
                    detail.get("correct_answer", "") if isinstance(detail, dict) else ""
                )
                is_correct = (
                    detail.get("is_correct", False)
                    if isinstance(detail, dict)
                    else False
                )

                result = "✓" if is_correct else "✗"
                # 根据结果设置行颜色
                tag = "correct" if is_correct else "wrong"
                tree.insert(
                    "",
                    tk.END,
                    values=(problem, student_answer, correct_answer, result),
                    tags=(tag,),
                )

        # 设置行颜色
        tree.tag_configure("correct", foreground="green")
        tree.tag_configure("wrong", foreground="red")

        # 添加返回按钮
        button_frame = tk.Frame(self.student_content_frame)
        button_frame.pack(pady=20)
        back_button = tk.Button(
            button_frame,
            text="返回",
            command=lambda: self.student_self_practice_gui(),
            bg=self.colors["secondary"],
            fg="white",
            font=("Arial", 12),
        )
        back_button.pack()

        # 操作按钮
        button_frame = tk.Frame(self.student_content_frame)
        button_frame.pack(pady=20)

        def new_practice():
            self.student_self_practice_gui()

        def review_wrong():
            # 收集错题
            wrong_problems = []
            details = grade_data.get("details", {})

            # 如果details是字典
            if isinstance(details, dict):
                for key in details.keys():
                    detail = details[key]
                    if isinstance(detail, dict) and not detail.get("is_correct", True):
                        wrong_problems.append(detail.get("problem", ""))
            # 如果details是列表
            else:
                for detail in details:
                    if isinstance(detail, dict) and not detail.get("is_correct", True):
                        wrong_problems.append(detail.get("problem", ""))

            if wrong_problems:
                self.review_wrong_questions(wrong_problems)
            else:
                messagebox.showinfo("提示", "没有错题可以复习")

        tk.Button(
            button_frame,
            text="新的练习",
            command=new_practice,
            bg=self.colors["primary_light"],
            fg="white",
        ).pack(side=tk.LEFT, padx=10)

        tk.Button(
            button_frame,
            text="复习错题",
            command=review_wrong,
            bg=self.colors["accent"],
            fg="white",
        ).pack(side=tk.LEFT, padx=10)

        tk.Button(
            button_frame,
            text="返回主菜单",
            command=self.show_student_welcome,
            bg=self.colors["secondary_light"],
            fg="white",
        ).pack(side=tk.LEFT, padx=10)

    def review_wrong_questions(self, wrong_problems):
        """复习错题"""
        # 清除内容区域
        for widget in self.student_content_frame.winfo_children():
            widget.destroy()

        # 返回按钮
        back_frame = tk.Frame(self.student_content_frame)
        back_frame.pack(fill=tk.X, padx=10, pady=10)

        tk.Button(
            back_frame,
            text="← 返回",
            command=self.show_student_welcome,
            bg=self.colors["secondary_light"],
            fg="white",
        ).pack(anchor=tk.W)

        tk.Label(
            self.student_content_frame, text="错题复习", font=("Arial", 18, "bold")
        ).pack(pady=20)

        tk.Label(
            self.student_content_frame,
            text=f"共有 {len(wrong_problems)} 道错题需要复习",
            font=("Arial", 14),
        ).pack(pady=10)

        # 创建复习区域
        review_frame = tk.Frame(self.student_content_frame)
        review_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # 创建文本框显示错题
        text_area = scrolledtext.ScrolledText(
            review_frame, width=80, height=20, font=("Courier", 11)
        )
        text_area.pack(fill=tk.BOTH, expand=True)

        for i, problem in enumerate(wrong_problems, 1):
            text_area.insert(tk.END, f"{i}. {problem}\n\n")

        text_area.config(state="disabled")

        # 重新练习按钮
        def redo_wrong():
            # 使用错题生成新的练习
            self.current_problems = wrong_problems
            self.start_practice_session(wrong_problems, False)

        tk.Button(
            self.student_content_frame,
            text="重新练习这些题目",
            command=redo_wrong,
            bg=self.colors["success"],
            fg="white",
        ).pack(pady=20)

    def student_view_grades_gui(self):
        """学生查看成绩（GUI版本）"""
        # 清除内容区域
        for widget in self.student_content_frame.winfo_children():
            widget.destroy()

        # 返回按钮
        back_frame = tk.Frame(self.student_content_frame)
        back_frame.pack(fill=tk.X, padx=10, pady=10)

        tk.Button(
            back_frame,
            text="← 返回",
            command=self.show_student_welcome,
            bg=self.colors["secondary_light"],
            fg="white",
        ).pack(anchor=tk.W)

        tk.Label(
            self.student_content_frame, text="我的成绩", font=("Arial", 18, "bold")
        ).pack(pady=20)

        # 获取所有答案，过滤出当前学生的
        all_answers = self.homework_manager.load_all_answers()
        student_answers = {}

        for key, answers in all_answers.items():
            if key.endswith(f"_{self.current_student_id}"):
                student_answers[key] = answers

        if not student_answers:
            tk.Label(
                self.student_content_frame, text="暂无成绩记录", font=("Arial", 14)
            ).pack(pady=50)
            return

        # 创建成绩列表
        list_frame = tk.Frame(self.student_content_frame)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # 创建Treeview，添加更多详细信息列
        columns = (
            "作业ID",
            "提交时间",
            "总题目数",
            "已答题数",
            "正确题数",
            "错误题数",
            "得分",
            "状态",
        )
        tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=10)

        # 设置列宽
        column_widths = {
            "作业ID": 120,
            "提交时间": 160,
            "总题目数": 100,
            "已答题数": 100,
            "正确题数": 100,
            "错误题数": 100,
            "得分": 100,
            "状态": 100,
        }

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=column_widths[col], anchor=tk.CENTER)

        # 添加滚动条
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)

        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        all_grades = self.homework_manager.load_student_grades(self.current_student_id)
        # 添加数据
        for key, answer_record in student_answers.items():
            hw_id = f"{key.split('_')[0]}_{key.split('_')[1]}_{key.split('_')[2]}"
            submitted = answer_record.get("submitted_at", "未知")

            # 获取作业信息以了解总题目数
            homework = self.homework_manager.load_homework(hw_id)
            total_problems = homework.get("problem_count", 0) if homework else 0

            # 获取学生提交的答案数量
            answers = answer_record.get("answers", {})
            answered_count = len(answers)

            # 获取状态（待批改/已批改）
            status = "已批改" if answer_record.get("graded", False) else "待批改"

            # 尝试获取成绩
            score = "未知"
            correct_count = "-"
            incorrect_count = "-"

            if status == "已批改":
                if hw_id in all_grades:
                    grade_data = all_grades[hw_id].get("grade_data", {})
                    score = grade_data.get("percentage", "未知")
                    correct_count = grade_data.get("correct_count", 0)
                    incorrect_count = grade_data.get("total", 0) - correct_count

            tree.insert(
                "",
                tk.END,
                values=(
                    hw_id,
                    submitted,
                    total_problems,
                    answered_count,
                    correct_count,
                    incorrect_count,
                    score,
                    status,
                ),
            )

    def student_view_available_homework(self):
        """学生查看待完成作业"""
        # 这个功能已经包含在student_do_homework_gui中
        self.student_do_homework_gui()

    def student_practice_statistics(self):
        """学生练习统计"""
        # 清除内容区域
        for widget in self.student_content_frame.winfo_children():
            widget.destroy()

        tk.Label(
            self.student_content_frame, text="练习统计", font=("Arial", 18, "bold")
        ).pack(pady=20, fill=tk.X)

        # 获取学生练习记录
        try:
            student_records = self.homework_manager.load_student_practice_records(
                self.current_student_id
            )
        except Exception as e:
            messagebox.showerror("错误", f"加载练习记录失败: {e}")
            return

        if not student_records:
            empty_frame = tk.Frame(self.student_content_frame)
            empty_frame.pack(expand=True, fill=tk.BOTH)
            tk.Label(empty_frame, text="暂无练习记录", font=("Arial", 14)).pack(
                expand=True
            )
            return

        # 统计总览 - 实时计算
        total_practice = len(student_records)

        # 从字典值中获取记录数据
        records_list = (
            list(student_records.values())
            if isinstance(student_records, dict)
            else student_records
        )

        # 实时计算总题目数、总正确数和总错误数
        total_problems = sum(
            record.get("practice_data", {}).get("total_problems", 0)
            for record in records_list
        )
        total_correct = sum(
            record.get("practice_data", {}).get("correct_count", 0)
            for record in records_list
        )
        total_wrong = total_problems - total_correct
        overall_accuracy = (
            (total_correct / total_problems) * 100 if total_problems > 0 else 0
        )

        # 创建统计卡片 - 优化为响应式布局
        stats_frame = tk.Frame(self.student_content_frame)
        stats_frame.pack(pady=20, padx=20, fill=tk.BOTH)

        # 使用网格布局管理器，让卡片在不同屏幕尺寸下自适应排列
        # 首先确定屏幕宽度，以便调整列数
        screen_width = self.student_content_frame.winfo_screenwidth()
        if screen_width < 800:
            cols = 2  # 小屏幕显示2列
        elif screen_width < 1200:
            cols = 3  # 中等屏幕显示3列
        else:
            cols = 5  # 大屏幕显示5列

        stats_cards = [
            ("总练习次数", f"{total_practice}", self.colors["primary"]),
            ("总题目数", f"{total_problems}", self.colors["secondary"]),
            ("总正确数", f"{total_correct}", self.colors["success"]),
            ("总错误数", f"{total_wrong}", self.colors["danger"]),
            ("整体正确率", f"{overall_accuracy:.1f}%", self.colors["accent"]),
        ]

        for i, (title, value, color) in enumerate(stats_cards):
            card_frame = tk.Frame(
                stats_frame, relief=tk.RIDGE, borderwidth=2, bg=color, padx=15, pady=10
            )
            card_frame.grid(
                row=i // cols, column=i % cols, padx=10, pady=10, sticky="nsew"
            )

            # 设置列权重，使卡片在窗口调整大小时能够自适应
            stats_frame.grid_columnconfigure(i % cols, weight=1)

            title_label = tk.Label(
                card_frame, text=title, font=("Arial", 12), bg=color, fg="white"
            )
            title_label.pack()
            value_label = tk.Label(
                card_frame, text=value, font=("Arial", 16, "bold"), bg=color, fg="white"
            )
            value_label.pack()

        # 时间范围选择
        time_range_frame = tk.Frame(self.student_content_frame)
        time_range_frame.pack(pady=20)

        tk.Label(time_range_frame, text="时间范围:", font=("Arial", 12)).pack(
            side=tk.LEFT, padx=10
        )

        time_range_var = tk.StringVar(value="7")
        time_range_options = [
            ("近7天", "7"),
            ("近30天", "30"),
            ("近3个月", "90"),
            ("全部", "all"),
        ]

        for text, value in time_range_options:
            ttk.Radiobutton(
                time_range_frame, text=text, variable=time_range_var, value=value
            ).pack(side=tk.LEFT, padx=10)

        # 显示统计图表
        import warnings
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        import matplotlib.pyplot as plt

        # 设置Matplotlib支持中文显示
        plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "DejaVu Sans"]
        plt.rcParams["axes.unicode_minus"] = False  # 解决负号显示问题
        # 抑制Matplotlib的除零警告
        warnings.filterwarnings("ignore", category=RuntimeWarning, module="matplotlib")

        # 按日期统计正确率
        date_stats = {}
        for record in records_list:
            practice_time = record.get("practice_time", "")
            if practice_time:
                date = practice_time.split(" ")[0]
                # 从practice_data字典中获取正确的数据
                practice_data = record.get("practice_data", {})
                correct_count = practice_data.get("correct_count", 0)
                total_problems = practice_data.get("total_problems", 0)

                # 只统计有效的练习记录
                if date and total_problems > 0:
                    if date not in date_stats:
                        date_stats[date] = {"correct": 0, "total": 0}
                    date_stats[date]["correct"] += correct_count
                    date_stats[date]["total"] += total_problems

        # 准备图表数据
        dates = sorted(date_stats.keys())
        accuracy_by_date = [
            (date_stats[date]["correct"] / date_stats[date]["total"]) * 100
            if date_stats[date]["total"] > 0
            else 0
            for date in dates
        ]

        # 创建正确率趋势图
        plt.figure(figsize=(8, 4))
        if dates and len(dates) > 1:
            plt.plot(dates, accuracy_by_date, marker="o", color=self.colors["primary"])
            plt.title("正确率趋势图")
            plt.xlabel("日期")
            plt.ylabel("正确率(%)")
            plt.grid(True, alpha=0.3)
            plt.xticks(rotation=45)
        elif dates:
            # 只有一个数据点时使用散点图
            plt.scatter(dates, accuracy_by_date, s=100, color=self.colors["primary"])
            plt.title("正确率趋势图")
            plt.xlabel("日期")
            plt.ylabel("正确率(%)")
            plt.grid(True, alpha=0.3)
            plt.xticks(rotation=45)
        else:
            plt.text(0.5, 0.5, "暂无练习数据", ha="center", va="center", fontsize=14)
            plt.title("正确率趋势图")
        plt.tight_layout()

        # 创建错题类型分析
        wrong_by_type = {}
        for record in records_list:
            ptype = record.get("practice_data", {}).get("practice_type", "unknown")
            if ptype not in wrong_by_type:
                wrong_by_type[ptype] = 0
            # 从practice_data字典中获取错误数
            wrong_count = record.get("practice_data", {}).get("wrong_count", 0)
            wrong_by_type[ptype] += wrong_count

        # 显示图表
        chart_frame = tk.Frame(self.student_content_frame)
        chart_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # 添加正确率趋势图
        canvas1 = FigureCanvasTkAgg(plt.gcf(), master=chart_frame)
        canvas1.draw()
        canvas1.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # 添加错题类型分析饼图
        plt.figure(figsize=(8, 4))
        if wrong_by_type:
            labels = list(wrong_by_type.keys())
            values = list(wrong_by_type.values())
            plt.pie(values, labels=labels, autopct="%1.1f%%", startangle=90)
            plt.title("错题类型分析")
        else:
            plt.text(0.5, 0.5, "暂无错题数据", ha="center", va="center", fontsize=14)
            plt.title("错题类型分析")
        plt.axis("equal")  # 保证饼图是圆形

        canvas2 = FigureCanvasTkAgg(plt.gcf(), master=chart_frame)
        canvas2.draw()
        canvas2.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # 导出按钮
        def export_report():
            try:
                # 创建一个新的报告文件
                import pandas as pd
                from datetime import datetime

                # 创建练习记录数据框
                df = pd.DataFrame(student_records)

                # 生成文件名
                filename = f"practice_report_{self.current_student_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"

                # 保存到Excel
                df.to_excel(filename, index=False)

                messagebox.showinfo("成功", f"练习报告已导出为: {filename}")
            except Exception as e:
                messagebox.showerror("错误", f"导出报告失败: {e}")

        export_btn = tk.Button(
            self.student_content_frame,
            text="导出练习报告",
            command=export_report,
            bg=self.colors["success"],
            fg="white",
        )
        export_btn.pack(pady=20)

        # 返回按钮
        tk.Button(
            self.student_content_frame,
            text="返回",
            command=self.show_student_welcome,
            bg=self.colors["secondary_light"],
            fg="white",
        ).pack(pady=20)

    def student_export_grades(self):
        """学生导出成绩"""
        dialog = tk.Toplevel(self.root)
        dialog.title("导出成绩")
        dialog.geometry("400x300")
        dialog.transient(self.root)
        dialog.grab_set()

        tk.Label(dialog, text="导出我的成绩", font=("Arial", 14, "bold")).pack(pady=20)

        def export_json():
            file_path = filedialog.asksaveasfilename(
                defaultextension=".json",
                filetypes=[("JSON文件", "*.json"), ("所有文件", "*.*")],
                initialfile=f"grades_{self.current_student_id}.json",
            )
            if file_path:
                # 获取学生相关数据
                all_answers = self.homework_manager.load_all_answers()
                student_data = {}

                for key, answers in all_answers.items():
                    if key.endswith(f"_{self.current_student_id}"):
                        student_data[key] = answers

                with open(file_path, "w", encoding="utf-8") as f:
                    json.dump(student_data, f, ensure_ascii=False, indent=2)
                messagebox.showinfo("成功", f"成绩数据已导出到:\n{file_path}")

        def export_text():
            file_path = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("文本文件", "*.txt"), ("所有文件", "*.*")],
                initialfile=f"grades_report_{self.current_student_id}.txt",
            )
            if not file_path:
                return

            try:
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(f"学生成绩报告 - {self.current_student_id}\n")
                    f.write("=" * 50 + "\n")
                    f.write(
                        f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
                    )

                    # 获取学生相关数据
                    all_answers = self.homework_manager.load_all_answers()

                    f.write("作业提交记录:\n")
                    for key, answers in all_answers.items():
                        if key.endswith(f"_{self.current_student_id}"):
                            hw_id = f"{key.split('_')[0]}_{key.split('_')[1]}_{key.split('_')[2]}"
                            submitted = answers.get("submitted_at", "未知")
                            answer_count = len(
                                [k for k in answers.keys() if k != "submitted_at"]
                            )
                            f.write(
                                f"  作业: {hw_id}, 提交时间: {submitted}, 完成题目: {answer_count}\n"
                            )

                messagebox.showinfo("成功", f"成绩报告已导出到:\n{file_path}")

            except Exception as e:
                messagebox.showerror("错误", f"导出失败: {e}")

        tk.Button(dialog, text="导出为JSON格式", command=export_json, width=20).pack(
            pady=10
        )

        tk.Button(dialog, text="导出为文本报告", command=export_text, width=20).pack(
            pady=10
        )

    def change_student_id(self):
        """重新登录"""
        self.current_student_id = None
        self.create_main_interface()

    def student_settings(self):
        """学生个人设置"""
        dialog = tk.Toplevel(self.root)
        dialog.title("个人设置")
        dialog.geometry("400x300")
        dialog.transient(self.root)
        dialog.grab_set()

        tk.Label(dialog, text="个人设置", font=("Arial", 16, "bold")).pack(pady=20)

        tk.Label(
            dialog, text=f"当前学号: {self.current_student_id}", font=("Arial", 12)
        ).pack(pady=10)

        def change_id():
            dialog.destroy()
            self.change_student_id()

        tk.Button(
            dialog,
            text="切换账号",
            command=change_id,
            bg=self.colors["accent"],
            fg="white",
        ).pack(pady=10)

        # 其他设置选项
        settings_frame = tk.Frame(dialog)
        settings_frame.pack(pady=20)

        tk.Label(settings_frame, text="练习设置:").grid(
            row=0, column=0, sticky=tk.W, pady=5
        )

        # 默认题目数量
        tk.Label(settings_frame, text="默认题目数量:").grid(
            row=1, column=0, sticky=tk.W, pady=5
        )
        default_count = tk.StringVar(value="10")
        tk.Entry(settings_frame, textvariable=default_count, width=10).grid(
            row=1, column=1, sticky=tk.W, pady=5
        )

        # 是否自动保存
        tk.Label(settings_frame, text="自动保存练习:").grid(
            row=2, column=0, sticky=tk.W, pady=5
        )
        auto_save_var = tk.BooleanVar(value=True)
        tk.Checkbutton(settings_frame, variable=auto_save_var).grid(
            row=2, column=1, sticky=tk.W, pady=5
        )

        def save_settings():
            # 这里可以保存设置
            messagebox.showinfo("成功", "设置已保存")
            dialog.destroy()

        tk.Button(
            dialog,
            text="保存设置",
            command=save_settings,
            bg=self.colors["success"],
            fg="white",
        ).pack(pady=20)


def main():
    """主函数"""
    root = tk.Tk()
    app = ArithmeticPracticeGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
