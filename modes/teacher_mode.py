from datetime import datetime
from generators.problem_generator import generate_mixed_problems
from validators.problem_validator import validate_problems
from utils.input_utils import get_valid_problem_count, get_deadline_input
from utils.display_utils import display_problems
from grading.auto_grader import auto_grade_answers
from models.operation_base import OperationBase
from models.binary_operation import AdditionOperation, SubtractionOperation
import random
import os


def teacher_create_homework(homework_manager):
    """老师创建作业"""
    os.system('cls' if os.name == 'nt' else 'clear')  # 清屏
    print("\n" + "=" * 50)
    print("👨‍🏫 创建新作业")
    print("=" * 50)

    all_problems = []
    deadline = get_deadline_input()
    
    # 初始化题库对象
    operation_base = OperationBase()

    while True:
        print("\n请选择出题方式：")
        print("1. 手动输入题目")
        print("2. 自动生成题目")
        print("3. 从题库中选择题目")
        print("4. 完成出题")

        try:
            choice = int(input("请输入选项代号（1-4）："))

            if choice == 1:
                # 手动输入题目
                print("\n📝 手动输入题目模式")
                print("请输入题目，格式如：12 + 34 = 46 或 56 - 23 = 33")
                print("输入 'done' 结束输入")

                manual_problems = []
                while True:
                    problem = input("请输入题目: ").strip()
                    if problem.lower() == 'done':
                        break
                    if problem:
                        manual_problems.append(problem)

                # 验证手动输入的题目
                if manual_problems:
                    valid_problems, invalid_problems = validate_problems(manual_problems)

                    # 显示验证结果
                    if valid_problems:
                        print(f"\n✅ 有效题目 ({len(valid_problems)} 道):")
                        for i, problem in enumerate(valid_problems, 1):
                            print(f"  {i}. {problem}")

                        # 添加到总题目列表
                        all_problems.extend(valid_problems)
                        # 去重
                        all_problems = list(set(all_problems))

                        # 将有效题目添加到题库
                        for problem in valid_problems:
                            if " + " in problem:
                                parts = problem.split(" = ")
                                operands = parts[0].split(" + ")
                                operation = AdditionOperation(int(operands[0]), int(operands[1]))
                            elif " - " in problem:
                                parts = problem.split(" = ")
                                operands = parts[0].split(" - ")
                                operation = SubtractionOperation(int(operands[0]), int(operands[1]))
                            operation_base.add_operation(operation)

                    if invalid_problems:
                        print(f"\n❌ 无效题目 ({len(invalid_problems)} 道):")
                        for i, (problem, reason) in enumerate(invalid_problems, 1):
                            print(f"  {i}. {problem} - 原因: {reason}")

                    print(f"\n📊 当前总题目数: {len(all_problems)}")

            elif choice == 2:
                # 自动生成题目
                print("\n🤖 自动生成题目模式")
                count = get_valid_problem_count()
                auto_problems = generate_mixed_problems(count)

                # 添加到总题目列表
                all_problems.extend(auto_problems)
                # 去重
                all_problems = list(set(all_problems))

                # 将生成的题目添加到题库
                for problem_str in auto_problems:
                    if " + " in problem_str:
                        parts = problem_str.split(" = ")
                        operands = parts[0].split(" + ")
                        operation = AdditionOperation(int(operands[0]), int(operands[1]))
                    elif " - " in problem_str:
                        parts = problem_str.split(" = ")
                        operands = parts[0].split(" - ")
                        operation = SubtractionOperation(int(operands[0]), int(operands[1]))
                    operation_base.add_operation(operation)

                print(f"✅ 已生成 {len(auto_problems)} 道题目")
                print(f"📊 当前总题目数: {len(all_problems)}")

            elif choice == 3:
                # 从题库中选择题目
                print("\n📚 从题库中选择题目")
                
                if not operation_base.get_operations():
                    print("题库中暂无题目，请先生成题目")
                    input("按回车键继续...")
                    continue
                
                print("请选择选择方式：")
                print("1. 手动从题库中选择")
                print("2. 让系统自动随机抽取")
                
                try:
                    select_choice = int(input("请选择（1-2）："))
                    
                    if select_choice == 1:
                        # 手动选择
                        selected_problems = teacher_select_from_operation_base(operation_base)
                        if selected_problems:
                            # 转换为字符串列表
                            problem_strings = [str(p) for p in selected_problems]
                            all_problems.extend(problem_strings)
                            # 去重
                            all_problems = list(set(all_problems))
                            print(f"✅ 已从题库中选择 {len(selected_problems)} 道题目")
                            print(f"📊 当前总题目数: {len(all_problems)}")
                    
                    elif select_choice == 2:
                        # 自动随机抽取
                        count = get_valid_problem_count()
                        random_operations = operation_base.get_random_operations(count)
                        # 转换为字符串列表
                        problem_strings = [str(p) for p in random_operations]
                        all_problems.extend(problem_strings)
                        # 去重
                        all_problems = list(set(all_problems))
                        print(f"✅ 已从题库中随机抽取 {len(random_operations)} 道题目")
                        print(f"📊 当前总题目数: {len(all_problems)}")
                    
                    else:
                        print("❌ 无效选择")
                        input("按回车键继续...")
                
                except ValueError:
                    print("❌ 输入无效")
                    input("按回车键继续...")

            elif choice == 4:
                # 完成出题
                if not all_problems:
                    print("❌ 还没有添加任何题目，请先添加题目")
                    input("按回车键继续...")
                    continue

                print(f"\n📊 最终作业题目 ({len(all_problems)} 道):")
                display_problems(all_problems, show_answers=True)

                # 保存作业
                homework_id = homework_manager.save_homework(all_problems, deadline=deadline)
                if homework_id:
                    print("\n📝 作业创建成功！")
                    print(f"📋 作业ID: {homework_id}")
                    if deadline:
                        print(f"⏰ 截止时间: {deadline}")
                    print("请将作业ID告知学生")
                    # 等待用户确认后再继续
                    input("\n按回车键继续...")
                break
            else:
                print("❌ 无效选择，请输入1-4")
                input("按回车键继续...")

        except ValueError:
            print("❌ 输入无效，请输入数字1-4")
            input("按回车键继续...")
        except Exception as e:
            print(f"❌ 发生错误: {e}")
            input("按回车键继续...")


def teacher_select_from_operation_base(operation_base):
    """老师从题库中手动选择题目"""
    selected_operations = []
    page = 1
    per_page = 10
    last_error_message = ""  # 用于存储上一次的错误信息
    
    while True:
        os.system('cls' if os.name == 'nt' else 'clear')  # 清屏
        operations, total_pages = operation_base.get_operations_paginated(page, per_page)
        
        if not operations:
            print("题库中没有更多题目")
            # 添加是否继续生成题目的选项
            generate_more = input("是否生成更多题目？(y/n): ").strip().lower()
            if generate_more in ['y', 'yes', '是']:
                print("正在生成更多题目...")
                operation_base.generate_new_operations(10)  # 生成10个新题目
                operation_base.save_operations()
                print("已生成10个新题目")
                # 重新获取分页信息
                operations, total_pages = operation_base.get_operations_paginated(page, per_page)
                if not operations:
                    continue
            else:
                input("按回车键继续...")
                break
            
        print(f"\n📖 题库题目 (第 {page}/{total_pages} 页)")
        print("-" * 60)
        
        for i, operation in enumerate(operations, 1):
            print(f"{i}. {operation}")
        
        # 显示错误信息（如果有的话）
        if last_error_message:
            print(f"\n❌ {last_error_message}")
            input("按回车键继续...")
            last_error_message = ""  # 显示后清除错误信息
        
        print("\n操作选项:")
        print("n - 下一页")
        print("p - 上一页")
        print("g <页码> - 跳转到指定页")
        print("<题目序号> - 选择题目（可多次选择）")
        print("done - 完成选择")
        
        user_input = input("请输入操作: ").strip()
        
        if user_input.lower() == 'n':
            if page < total_pages:
                page += 1
            else:
                last_error_message = "已经是最后一页"
                # 在最后一页添加是否继续生成题目的选项
                generate_more = input("是否生成更多题目？(y/n): ").strip().lower()
                if generate_more in ['y', 'yes', '是']:
                    print("正在生成更多题目...")
                    operation_base.generate_new_operations(10)  # 生成10个新题目
                    operation_base.save_operations()
                    print("已生成10个新题目")
                    # 更新总页数并刷新当前页数据
                    _, total_pages = operation_base.get_operations_paginated(page, per_page)
                    operations, _ = operation_base.get_operations_paginated(page, per_page)
                else:
                    print("未生成新题目")
                
        elif user_input.lower() == 'p':
            if page > 1:
                page -= 1
            else:
                last_error_message = "已经是第一页"
                
        elif user_input.lower().startswith('g '):
            try:
                target_page = int(user_input[2:])
                if 1 <= target_page <= total_pages:
                    page = target_page
                else:
                    last_error_message = f"页码应在 1 到 {total_pages} 之间"
            except ValueError:
                last_error_message = "请输入有效的页码"
                
        elif user_input.lower() == 'done':
            break
            
        else:
            try:
                index = int(user_input)
                if 1 <= index <= len(operations):
                    selected_op = operations[index-1]
                    if selected_op not in selected_operations:
                        selected_operations.append(selected_op)
                        print(f"✅ 已选择: {selected_op}")
                        input("按回车键继续...")  # 等待用户确认
                    else:
                        last_error_message = "该题目已被选择"
                else:
                    last_error_message = "无效的题目序号"
            except ValueError:
                last_error_message = "请输入有效的操作"
    
    return selected_operations


def teacher_select_ungraded_answer(homework_manager):
    """老师选择要批改的未批改答案"""
    os.system('cls' if os.name == 'nt' else 'clear')  # 清屏
    ungraded_list = homework_manager.get_ungraded_answers_list()
    
    if not ungraded_list:
        print("✅ 目前没有需要批改的作业")
        return None
    
    print(f"\n发现有 {len(ungraded_list)} 份未批改的作业：")
    print("-" * 60)
    
    for i, answer_data in enumerate(ungraded_list, 1):
        print(f"{i}. 作业: {answer_data['homework_id']}")
        print(f"   学生: {answer_data['student_id']}")
        print(f"   题目数: {answer_data['problem_count']}")
        print(f"   提交时间: {answer_data['submitted_at']}")
        print()
    
    while True:
        try:
            choice = int(input(f"请选择要批改的作业 (1-{len(ungraded_list)})，输入0返回: "))
            if choice == 0:
                return None
            elif 1 <= choice <= len(ungraded_list):
                return ungraded_list[choice - 1]
            else:
                print("❌ 无效选择，请重新输入")
                input("按回车键继续...")
        except ValueError:
            print("❌ 输入无效，请输入数字")
            input("按回车键继续...")


def teacher_manual_grade(homework_manager, answer_data):
    """老师手动批改作业"""
    os.system('cls' if os.name == 'nt' else 'clear')  # 清屏
    homework_id = answer_data['homework_id']
    student_id = answer_data['student_id']
    homework = homework_manager.load_homework(homework_id)
    
    if not homework:
        print(f"❌ 找不到对应的作业: {homework_id}")
        input("按回车键继续...")
        return
    
    print(f"\n📝 手动批改作业: {homework_id}")
    print(f"👨‍🎓 学生: {student_id}")
    print(f"📊 题目数量: {len(homework['problems'])}")
    
    correct_count = 0
    total_count = len(homework['problems'])
    grade_details = {}
    
    print("\n开始批改（输入 'c' 表示正确，其他输入表示错误）:")
    print("-" * 50)
    
    for i, problem in enumerate(homework['problems']):
        # 提取正确答案
        correct_answer = int(problem.split('=')[1].strip())
        
        # 获取学生答案
        student_answer = answer_data['answers'].get(str(i), "未作答")
        
        print(f"\n{i+1}. 题目: {problem.split('=')[0]}= ?")
        print(f"   学生答案: {student_answer}")
        print(f"   正确答案: {correct_answer}")
        
        # 老师判断
        while True:
            judgment = input("   批改结果 (c=正确, 其他=错误): ").strip().lower()
            if judgment == 'c':
                is_correct = True
                correct_count += 1
                print("   ✅ 标记为正确")
                break
            else:
                is_correct = False
                print("   ❌ 标记为错误")
                break
        
        grade_details[str(i)] = {
            'problem': problem,
            'student_answer': student_answer,
            'correct_answer': correct_answer,
            'is_correct': is_correct,
            'teacher_judgment': True
        }
    
    # 计算得分
    score = correct_count
    
    grade_data = {
        "score": score,
        "total": total_count,
        "correct_count": correct_count,
        "percentage": (score / total_count) * 100,
        "details": grade_details,
        "grading_method": "manual"
    }
    
    # 显示批改结果
    print("\n📊 批改完成！")
    print(f"得分: {score}/{total_count} ({grade_data['percentage']:.1f}%)")
    
    # 保存成绩
    homework_manager.save_grade(homework_id, student_id, grade_data)


def teacher_auto_grade(homework_manager, answer_data):
    """老师自动批改作业"""
    os.system('cls' if os.name == 'nt' else 'clear')  # 清屏
    homework_id = answer_data['homework_id']
    student_id = answer_data['student_id']
    homework = homework_manager.load_homework(homework_id)
    
    if not homework:
        print(f"❌ 找不到对应的作业: {homework_id}")
        input("按回车键继续...")
        return
    
    print(f"\n🤖 自动批改作业: {homework_id}")
    print(f"👨‍🎓 学生: {student_id}")
    
    # 自动批改
    grade_data = auto_grade_answers(homework['problems'], answer_data['answers'])
    
    # 显示批改详情
    print("\n📋 批改详情:")
    print("-" * 50)
    
    for i in range(len(homework['problems'])):
        detail = grade_data['details'][str(i)]
        status = "✅ 正确" if detail['is_correct'] else "❌ 错误"
        print(f"{i+1}. {detail['problem']} | 学生答案: {detail['student_answer']} | {status}")
    
    print("\n📊 自动批改完成！")
    print(f"得分: {grade_data['score']}/{grade_data['total']} ({grade_data['percentage']:.1f}%)")
    
    # 保存成绩
    homework_manager.save_grade(homework_id, student_id, grade_data)


def teacher_grade_homework(homework_manager):
    """老师批改作业"""
    os.system('cls' if os.name == 'nt' else 'clear')  # 清屏
    print("\n" + "=" * 50)
    print("👨‍🏫 批改作业")
    print("=" * 50)

    # 选择要批改的作业
    answer_data = teacher_select_ungraded_answer(homework_manager)
    if not answer_data:
        return
    
    # 选择批改方式
    print("\n请选择批改方式：")
    print("1. 手动批改")
    print("2. 自动批改")
    
    while True:
        try:
            choice = int(input("请输入选项代号（1-2）："))
            if choice == 1:
                teacher_manual_grade(homework_manager, answer_data)
                break
            elif choice == 2:
                teacher_auto_grade(homework_manager, answer_data)
                break
            else:
                print("❌ 无效选择，请输入1-2")
                input("按回车键继续...")
        except ValueError:
            print("❌ 输入无效，请输入数字1-2")
            input("按回车键继续...")


def teacher_view_grades(homework_manager):
    """老师查看成绩"""
    os.system('cls' if os.name == 'nt' else 'clear')  # 清屏
    print("\n" + "=" * 50)
    print("👨‍🏫 查看成绩")
    print("=" * 50)
    
    all_grades = homework_manager.load_all_grades()
    
    if not all_grades:
        print("暂无成绩记录")
        return
        
    # 按作业分组
    homework_grades = {}
    for grade_key, grade_data in all_grades.items():
        homework_id = grade_data['homework_id']
        if homework_id not in homework_grades:
            homework_grades[homework_id] = []
        homework_grades[homework_id].append(grade_data)
    
    for homework_id, grades in homework_grades.items():
        print(f"\n📋 作业: {homework_id}")
        print("-" * 40)
        for grade in grades:
            score = grade['grade_data']['score']
            total = grade['grade_data']['total']
            percentage = grade['grade_data'].get('percentage', (score/total)*100)
            student_id = grade['student_id']
            graded_at = grade['graded_at']
            grading_method = grade['grade_data'].get('grading_method', 'unknown')
            method_text = "手动" if grading_method == "manual" else "自动"
            
            print(f"👨‍🎓 {student_id}: {score}/{total} ({percentage:.1f}%) - {method_text}批改 - {graded_at}")


def teacher_export_to_excel(homework_manager):
    """导出作业和成绩到Excel文件"""
    try:
        import pandas as pd
        import os
        from datetime import datetime
        
        os.system('cls' if os.name == 'nt' else 'clear')  # 清屏
        print("\n" + "=" * 50)
        print("📤 导出到Excel")
        print("=" * 50)
        
        # 选择导出类型
        print("请选择导出内容:")
        print("1. 导出作业")
        print("2. 导出成绩")
        
        try:
            export_choice = int(input("请选择（1-2）: "))
        except ValueError:
            print("❌ 输入无效")
            input("按回车键继续...")
            return
            
        # 创建导出目录
        export_dir = "exports"
        if not os.path.exists(export_dir):
            os.makedirs(export_dir)
        
        if export_choice == 1:
            # 导出作业数据
            print("\n正在导出作业数据...")
            homework_list = homework_manager.get_available_homework_list()
            if homework_list:
                # 先导出作业总列表
                homework_summary = []
                for hw in homework_list:
                    homework_summary.append({
                        '作业ID': hw['id'],
                        '题目数量': hw['problem_count'],
                        '截止时间': hw['deadline'] if hw['deadline'] else '无',
                        '创建时间': hw['created_at']
                    })
                
                df_summary = pd.DataFrame(homework_summary)
                summary_filename = f"{export_dir}/作业列表_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
                df_summary.to_excel(summary_filename, index=False)
                print(f"✅ 作业总列表已导出到: {summary_filename}")
                
                # 再为每个作业单独导出详细内容
                exported_count = 0
                for hw in homework_list:
                    homework_detail = []
                    for i, problem in enumerate(hw['problems'], 1):
                        homework_detail.append({
                            '题号': i,
                            '题目内容': problem
                        })
                    
                    df_detail = pd.DataFrame(homework_detail)
                    detail_filename = f"{export_dir}/{hw['id']}_详细内容_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
                    df_detail.to_excel(detail_filename, index=False)
                    print(f"✅ 作业 {hw['id']} 已导出到: {detail_filename}")
                    exported_count += 1
                
                print(f"\n📊 导出完成，共导出 {exported_count} 个作业文件和 1 个总列表文件")
            else:
                print("❌ 没有可用的作业数据导出")
                input("按回车键继续...")
                
        elif export_choice == 2:
            # 导出成绩数据
            print("\n正在导出成绩数据...")
            grades_list = homework_manager.get_all_grades_list()
            if grades_list:
                grades_data = []
                for grade in grades_list:
                    grades_data.append({
                        '作业ID': grade['homework_id'],
                        '学生ID': grade['student_id'],
                        '得分': grade['score'],
                        '总分': grade['total'],
                        '百分比': f"{(grade['score']/grade['total'])*100:.1f}%",
                        '批改方式': '手动' if grade['grading_method'] == 'manual' else '自动',
                        '批改时间': grade['graded_at']
                    })
                
                df_grades = pd.DataFrame(grades_data)
                grades_filename = f"{export_dir}/成绩列表_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
                df_grades.to_excel(grades_filename, index=False)
                print(f"✅ 成绩数据已导出到: {grades_filename}")
            else:
                print("❌ 没有可用的成绩数据导出")
                input("按回车键继续...")
        else:
            print("❌ 无效选择")
            input("按回车键继续...")
            
    except ImportError:
        print("❌ 未安装pandas库，无法导出到Excel。请运行: pip install pandas openpyxl")
        input("按回车键继续...")
    except Exception as e:
        print(f"❌ 导出过程中发生错误: {e}")
        input("按回车键继续...")


def teacher_batch_create_homework(homework_manager):
    """老师批量生成作业"""
    os.system('cls' if os.name == 'nt' else 'clear')  # 清屏
    print("\n" + "=" * 50)
    print("👨‍🏫 批量创建作业")
    print("=" * 50)
    
    # 输入统一的截止时间
    deadline = get_deadline_input()
    
    # 收集批量作业信息
    batch_homeworks = []
    
    print("\n开始配置批量作业（输入'done'结束配置）:")
    
    while True:
        print(f"\n--- 配置第 {len(batch_homeworks) + 1} 个作业 ---")
        student_id = input("请输入学生ID (可选，直接回车表示不指定学生): ").strip()
        if student_id.lower() == 'done':
            break
            
        # 获取题目数量
        try:
            problem_count = int(input("请输入题目数量: "))
            if problem_count <= 0:
                print("❌ 题目数量必须大于0")
                input("按回车键继续...")
                continue
        except ValueError:
            print("❌ 请输入有效的数字")
            input("按回车键继续...")
            continue
            
        # 选择题目来源
        print("\n请选择题目来源:")
        print("1. 系统自动生成")
        print("2. 从题库中随机抽取")
        
        try:
            source_choice = int(input("请选择（1-2）: "))
            if source_choice not in [1, 2]:
                print("❌ 无效选择")
                input("按回车键继续...")
                continue
        except ValueError:
            print("❌ 输入无效")
            input("按回车键继续...")
            continue
            
        batch_homeworks.append({
            'student_id': student_id if student_id else None,  # None表示不指定学生
            'problem_count': problem_count,
            'source': 'generate' if source_choice == 1 else 'database'
        })
        
        # 询问是否继续添加
        more = input("是否继续添加作业配置? (y/n): ").strip().lower()
        if more not in ['y', 'yes', '是']:
            break
    
    if not batch_homeworks:
        print("❌ 未配置任何作业")
        input("按回车键继续...")
        return
        
    # 确认配置信息
    print("\n📊 批量作业配置预览:")
    print("-" * 50)
    for i, hw in enumerate(batch_homeworks, 1):
        student_text = hw['student_id'] if hw['student_id'] else "未指定学生"
        source_text = "系统生成" if hw['source'] == 'generate' else "题库抽取"
        print(f"{i}. 学生: {student_text} | 题数: {hw['problem_count']} | 来源: {source_text}")
    
    confirm = input("\n确认创建以上作业? (y/n): ").strip().lower()
    if confirm not in ['y', 'yes', '是']:
        print("❌ 取消批量创建作业")
        input("按回车键继续...")
        return
    
    # 创建作业
    created_count = 0
    operation_base = OperationBase()
    created_homeworks = []  # 保存创建的作业用于后续查阅
    
    for hw_config in batch_homeworks:
        try:
            student_id = hw_config['student_id']
            problem_count = hw_config['problem_count']
            source = hw_config['source']
            
            # 生成题目
            if source == 'generate':
                problems = generate_mixed_problems(problem_count)
                # 同时将新生成的题目加入题库
                for problem_str in problems:
                    if " + " in problem_str:
                        parts = problem_str.split(" = ")
                        operands = parts[0].split(" + ")
                        operation = AdditionOperation(int(operands[0]), int(operands[1]))
                    elif " - " in problem_str:
                        parts = problem_str.split(" = ")
                        operands = parts[0].split(" - ")
                        operation = SubtractionOperation(int(operands[0]), int(operands[1]))
                    operation_base.add_operation(operation)
            else:
                # 从题库中抽取
                operations = operation_base.get_random_operations(problem_count)
                problems = [str(op) for op in operations]
            
            # 保存作业，如果指定了学生ID则使用它，否则生成通用ID
            if student_id:
                homework_id = f"{student_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}"
            else:
                homework_id = f"HW_{datetime.now().strftime('%Y%m%d%H%M%S')}_{random.randint(1000, 9999)}"
                
            final_homework_id = homework_manager.save_homework(problems, deadline=deadline, homework_id=homework_id)
            
            if final_homework_id:
                student_text = student_id if student_id else "通用作业"
                created_count += 1
                print(f"✅ 为{student_text}创建作业成功，作业ID: {final_homework_id}")
                # 保存创建的作业信息
                created_homeworks.append({
                    'id': final_homework_id,
                    'student_id': student_id,
                    'problems': problems,
                    'deadline': deadline
                })
            else:
                print("❌ 创建作业失败")
                
        except Exception as e:
            print(f"❌ 创建作业时发生错误: {e}")
    
    print(f"\n📊 批量创建完成，成功创建 {created_count}/{len(batch_homeworks)} 个作业")
    
    # 询问是否查阅作业
    if created_homeworks:
        review = input("\n是否要查阅刚创建的作业? (y/n): ").strip().lower()
        if review in ['y', 'yes', '是']:
            teacher_review_batch_homework(homework_manager, created_homeworks)


def teacher_review_batch_homework(homework_manager, created_homeworks):
    """老师查阅批量创建的作业"""
    if not created_homeworks:
        print("❌ 没有作业可供查阅")
        return
    
    print("\n" + "=" * 50)
    print("📖 查阅批量创建的作业")
    print("=" * 50)
    
    # 按作业逐一查阅
    for i, homework in enumerate(created_homeworks):
        if not teacher_review_single_homework(homework_manager, homework, i+1, len(created_homeworks)):
            break  # 用户选择退出查阅


def teacher_review_single_homework(homework_manager, homework, current_index, total_count):
    """查阅单个作业，支持分页和编辑"""
    problems = homework['problems']
    homework_id = homework['id']
    page_size = 10
    current_page = 1
    total_pages = (len(problems) + page_size - 1) // page_size
    
    while True:
        os.system('cls' if os.name == 'nt' else 'clear')  # 清屏
        # 显示当前页题目
        start_idx = (current_page - 1) * page_size
        end_idx = min(start_idx + page_size, len(problems))
        current_problems = problems[start_idx:end_idx]
        
        print(f"\n📋 作业查阅: {homework_id} ({current_index}/{total_count})")
        print(f"📖 第 {current_page}/{total_pages} 页")
        print("-" * 50)
        
        for i, problem in enumerate(current_problems, start_idx + 1):
            print(f"{i}. {problem}")
        
        print("\n操作选项:")
        print("n - 下一页")
        if current_page > 1:
            print("p - 上一页")
        if current_page < total_pages:
            print("next - 下一个作业")
        if current_page > 1:
            print("prev - 上一个作业")
        print("regen - 重新生成此作业")
        print("regen_single - 重新生成指定题目")
        print("skip - 跳过此作业")
        print("exit - 退出查阅")
        
        choice = input("请选择操作: ").strip().lower()
        
        if choice == 'n':
            if current_page < total_pages:
                current_page += 1
            else:
                print("已经是最后一页")
        elif choice == 'p':
            if current_page > 1:
                current_page -= 1
            else:
                print("已经是第一页")
        elif choice == 'next':
            # 移动到下一个作业
            return True
        elif choice == 'prev':
            # 这里我们简单处理，实际应该返回到上一个作业
            print("此功能需要更复杂的实现，暂时不支持返回上一个作业")
        elif choice == 'regen':
            # 重新生成整个作业
            print("重新生成作业...")
            
            # 询问老师选择重新生成的方式
            print("\n请选择重新生成作业的方式：")
            print("1. 手动输入题目")
            print("2. 自动生成题目")
            print("3. 从题库中选择题目")
            
            try:
                regen_choice = int(input("请输入选项代号（1-3）："))
                
                new_problems = []
                operation_base = OperationBase()  # 初始化题库对象
                
                if regen_choice == 1:
                    # 手动输入题目
                    print("\n📝 手动输入题目模式")
                    print("请输入题目，格式如：12 + 34 = 46 或 56 - 23 = 33")
                    print("输入 'done' 结束输入")

                    manual_problems = []
                    while True:
                        problem = input("请输入题目: ").strip()
                        if problem.lower() == 'done':
                            break
                        if problem:
                            manual_problems.append(problem)

                    # 验证手动输入的题目
                    if manual_problems:
                        valid_problems, invalid_problems = validate_problems(manual_problems)

                        # 显示验证结果
                        if valid_problems:
                            print(f"\n✅ 有效题目 ({len(valid_problems)} 道):")
                            for i, problem in enumerate(valid_problems, 1):
                                print(f"  {i}. {problem}")
                            new_problems.extend(valid_problems)
                            
                            # 将有效题目添加到题库
                            for problem in valid_problems:
                                if " + " in problem:
                                    parts = problem.split(" = ")
                                    operands = parts[0].split(" + ")
                                    operation = AdditionOperation(int(operands[0]), int(operands[1]))
                                elif " - " in problem:
                                    parts = problem.split(" = ")
                                    operands = parts[0].split(" - ")
                                    operation = SubtractionOperation(int(operands[0]), int(operands[1]))
                                operation_base.add_operation(operation)

                        if invalid_problems:
                            print(f"\n❌ 无效题目 ({len(invalid_problems)} 道):")
                            for i, (problem, reason) in enumerate(invalid_problems, 1):
                                print(f"  {i}. {problem} - 原因: {reason}")

                elif regen_choice == 2:
                    # 自动生成题目
                    count = len(problems)  # 保持相同的题目数量
                    new_problems = generate_mixed_problems(count)
                    
                    # 将生成的题目添加到题库
                    for problem_str in new_problems:
                        if " + " in problem_str:
                            parts = problem_str.split(" = ")
                            operands = parts[0].split(" + ")
                            operation = AdditionOperation(int(operands[0]), int(operands[1]))
                        elif " - " in problem_str:
                            parts = problem_str.split(" = ")
                            operands = parts[0].split(" - ")
                            operation = SubtractionOperation(int(operands[0]), int(operands[1]))
                        operation_base.add_operation(operation)
                    
                    print(f"✅ 已生成 {len(new_problems)} 道题目")

                elif regen_choice == 3:
                    # 从题库中选择题目
                    print("\n📚 从题库中选择题目")
                    
                    if not operation_base.get_operations():
                        print("题库中暂无题目，请先生成题目")
                    else:
                        print("请选择选择方式：")
                        print("1. 手动从题库中选择")
                        print("2. 让系统自动随机抽取")
                        
                        try:
                            select_choice = int(input("请选择（1-2）："))
                            
                            if select_choice == 1:
                                # 手动选择
                                selected_problems = teacher_select_from_operation_base(operation_base)
                                if selected_problems:
                                    # 转换为字符串列表
                                    new_problems = [str(p) for p in selected_problems]
                                    print(f"✅ 已从题库中选择 {len(selected_problems)} 道题目")
                            
                            elif select_choice == 2:
                                # 自动随机抽取
                                count = len(problems)  # 保持相同的题目数量
                                random_operations = operation_base.get_random_operations(count)
                                # 转换为字符串列表
                                new_problems = [str(p) for p in random_operations]
                                print(f"✅ 已从题库中随机抽取 {len(random_operations)} 道题目")
                            
                            else:
                                print("❌ 无效选择")
                        
                        except ValueError:
                            print("❌ 输入无效")
                
                else:
                    print("❌ 无效选择")
                
                # 如果成功获取了新题目，则更新作业
                if new_problems:
                    # 更新作业
                    if homework_manager.update_homework_problems(homework_id, new_problems):
                        homework['problems'] = new_problems
                        problems = new_problems
                        total_pages = (len(problems) + page_size - 1) // page_size
                        current_page = 1
                        print("✅ 作业已重新生成")
                    else:
                        print("❌ 重新生成作业失败")
                        
            except ValueError:
                print("❌ 输入无效")
        elif choice == 'regen_single':
            # 重新生成指定题目
            try:
                problem_num = int(input("请输入要重新生成的题目编号: "))
                if 1 <= problem_num <= len(problems):
                    # 生成新题目替换指定位置的题目
                    new_problem = generate_mixed_problems(1)[0]
                    problems[problem_num - 1] = new_problem
                    # 更新作业
                    if homework_manager.update_homework_problems(homework_id, problems):
                        print("✅ 题目已重新生成")
                    else:
                        print("❌ 重新生成题目失败")
                else:
                    print("❌ 无效的题目编号")
            except ValueError:
                print("❌ 请输入有效的数字")
        elif choice == 'skip':
            # 跳过当前作业
            return True
        elif choice == 'exit':
            # 退出查阅
            return False
        else:
            print("❌ 无效的操作选项")


def teacher_manage_homework(homework_manager):
    """老师管理已布置的作业"""
    os.system('cls' if os.name == 'nt' else 'clear')  # 清屏
    print("\n" + "=" * 50)
    print("👨‍🏫 作业管理")
    print("=" * 50)
    
    homework_list = homework_manager.get_available_homework_list()
    
    if not homework_list:
        print("❌ 目前没有已布置的作业")
        return
    
    print(f"\n已布置的作业 ({len(homework_list)} 份):")
    print("-" * 60)
    
    for i, homework in enumerate(homework_list, 1):
        deadline_info = f"截止: {homework['deadline']}" if homework['deadline'] else "无截止时间"
        print(f"{i}. {homework['id']} - {homework['problem_count']}题 - {deadline_info}")
    
    while True:
        try:
            choice = int(input(f"\n请选择要管理的作业 (1-{len(homework_list)})，输入0返回: "))
            if choice == 0:
                return
            elif 1 <= choice <= len(homework_list):
                selected_homework = homework_list[choice - 1]
                teacher_manage_single_homework(homework_manager, selected_homework)
                break
            else:
                print("❌ 无效选择，请重新输入")
        except ValueError:
            print("❌ 输入无效，请输入数字")


def teacher_manage_single_homework(homework_manager, homework):
    """管理单个作业"""
    homework_id = homework['id']
    
    while True:
        os.system('cls' if os.name == 'nt' else 'clear')  # 清屏
        print(f"\n📋 作业管理: {homework_id}")
        print("-" * 40)
        print("1. 设置/修改截止时间")
        print("2. 修改题目内容")
        print("3. 删除作业")
        print("4. 返回上一级")
        
        try:
            choice = int(input("请选择操作（1-4）: "))
            
            if choice == 1:
                # 设置/修改截止时间
                new_deadline = get_deadline_input()
                if new_deadline is not None:
                    homework_manager.update_homework_deadline(homework_id, new_deadline)
            
            elif choice == 2:
                # 修改题目内容
                print(f"\n当前题目 ({len(homework['problems'])} 道):")
                display_problems(homework['problems'], show_answers=True)
                
                print("\n请选择修改方式:")
                print("1. 手动输入新题目")
                print("2. 自动生成新题目")
                
                try:
                    modify_choice = int(input("请选择（1-2）: "))
                    if modify_choice == 1:
                        # 手动输入新题目
                        print("\n📝 请输入新题目，格式如：12 + 34 = 46 或 56 - 23 = 33")
                        print("输入 'done' 结束输入")
                        
                        new_problems = []
                        while True:
                            problem = input("请输入题目: ").strip()
                            if problem.lower() == 'done':
                                break
                            if problem:
                                new_problems.append(problem)
                        
                        if new_problems:
                            homework_manager.update_homework_problems(homework_id, new_problems)
                            
                            # 将新题目添加到题库
                            operation_base = OperationBase()
                            for problem_str in new_problems:
                                if " + " in problem_str:
                                    parts = problem_str.split(" = ")
                                    operands = parts[0].split(" + ")
                                    operation = AdditionOperation(int(operands[0]), int(operands[1]))
                                elif " - " in problem_str:
                                    parts = problem_str.split(" = ")
                                    operands = parts[0].split(" - ")
                                    operation = SubtractionOperation(int(operands[0]), int(operands[1]))
                                operation_base.add_operation(operation)
                    
                    elif modify_choice == 2:
                        # 自动生成新题目
                        count = get_valid_problem_count()
                        new_problems = generate_mixed_problems(count)
                        homework_manager.update_homework_problems(homework_id, new_problems)
                        
                        # 将新题目添加到题库
                        operation_base = OperationBase()
                        for problem_str in new_problems:
                            if " + " in problem_str:
                                parts = problem_str.split(" = ")
                                operands = parts[0].split(" + ")
                                operation = AdditionOperation(int(operands[0]), int(operands[1]))
                            elif " - " in problem_str:
                                parts = problem_str.split(" = ")
                                operands = parts[0].split(" - ")
                                operation = SubtractionOperation(int(operands[0]), int(operands[1]))
                            operation_base.add_operation(operation)
                    
                    else:
                        print("❌ 无效选择")
                
                except ValueError:
                    print("❌ 输入无效")
            
            elif choice == 3:
                # 删除作业
                homework_manager.delete_homework(homework_id)
                break
            
            elif choice == 4:
                break
            
            else:
                print("❌ 无效选择，请输入1-4")
                
        except ValueError:
            print("❌ 输入无效，请输入数字1-4")
        except Exception as e:
            print(f"❌ 发生错误: {e}")


def teacher_manage_grades(homework_manager):
    """老师管理成绩"""
    os.system('cls' if os.name == 'nt' else 'clear')  # 清屏
    print("\n" + "=" * 50)
    print("👨‍🏫 成绩管理")
    print("=" * 50)
    
    grades_list = homework_manager.get_all_grades_list()
    
    if not grades_list:
        print("暂无成绩记录")
        return
    
    print(f"\n所有成绩记录 ({len(grades_list)} 条):")
    print("-" * 60)
    
    for i, grade in enumerate(grades_list, 1):
        method_text = "手动" if grade['grading_method'] == "manual" else "自动"
        print(f"{i}. {grade['homework_id']} - {grade['student_id']} - {grade['score']}/{grade['total']} - {method_text}批改")
    
    while True:
        try:
            choice = int(input(f"\n请选择要管理的成绩记录 (1-{len(grades_list)})，输入0返回: "))
            if choice == 0:
                return
            elif 1 <= choice <= len(grades_list):
                selected_grade = grades_list[choice - 1]
                teacher_manage_single_grade(homework_manager, selected_grade)
                break
            else:
                print("❌ 无效选择，请重新输入")
        except ValueError:
            print("❌ 输入无效，请输入数字")


def teacher_manage_single_grade(homework_manager, grade):
    """管理单个成绩记录"""
    homework_id = grade['homework_id']
    student_id = grade['student_id']
    
    while True:
        os.system('cls' if os.name == 'nt' else 'clear')  # 清屏
        print(f"\n📊 成绩管理: {homework_id} - {student_id}")
        print(f"当前成绩: {grade['score']}/{grade['total']}")
        print("-" * 40)
        print("1. 重新批改作业")
        print("2. 删除成绩记录")
        print("3. 返回上一级")
        
        try:
            choice = int(input("请选择操作（1-3）: "))
            
            if choice == 1:
                # 重新批改作业
                print("\n重新批改作业")
                print("1. 手动批改")
                print("2. 自动批改")
                
                try:
                    regrade_choice = int(input("请选择批改方式（1-2）: "))
                    
                    # 加载答案数据
                    all_answers = homework_manager.load_all_answers()
                    answer_key = f"{homework_id}_{student_id}"
                    answer_data = all_answers.get(answer_key)
                    
                    if not answer_data:
                        print("❌ 找不到对应的答案记录")
                        continue
                    
                    if regrade_choice == 1:
                        teacher_manual_grade(homework_manager, answer_data)
                    elif regrade_choice == 2:
                        teacher_auto_grade(homework_manager, answer_data)
                    else:
                        print("❌ 无效选择")
                
                except ValueError:
                    print("❌ 输入无效")
            
            elif choice == 2:
                # 删除成绩记录
                homework_manager.delete_grade(homework_id, student_id)
                break
            
            elif choice == 3:
                break
            
            else:
                print("❌ 无效选择，请输入1-3")
                
        except ValueError:
            print("❌ 输入无效，请输入数字1-3")
        except Exception as e:
            print(f"❌ 发生错误: {e}")


# 老师模式功能 - 原有功能

def teacher_mode(problem_manager, homework_manager):
    """老师主菜单"""
    while True:
        os.system('cls' if os.name == 'nt' else 'clear')  # 清屏
        print("\n" + "=" * 50)
        print("👨‍🏫 老师模式")
        print("=" * 50)
        print("1. 创建新作业")
        print("2. 批量创建作业")
        print("3. 批改作业")
        print("4. 作业管理")
        print("5. 成绩管理")
        print("6. 查看成绩")
        print("7. 导出到Excel")
        print("8. 返回主菜单")
        
        try:
            choice = int(input("请选择操作（1-8）："))
            
            if choice == 1:
                teacher_create_homework(homework_manager)
            elif choice == 2:
                teacher_batch_create_homework(homework_manager)
            elif choice == 3:
                teacher_grade_homework(homework_manager)
            elif choice == 4:
                teacher_manage_homework(homework_manager)
            elif choice == 5:
                teacher_manage_grades(homework_manager)
            elif choice == 6:
                teacher_view_grades(homework_manager)
            elif choice == 7:
                teacher_export_to_excel(homework_manager)
            elif choice == 8:
                break
            else:
                print("❌ 无效选择，请输入1-8")
                input("按回车键继续...")  # 等待用户确认
                
        except ValueError:
            print("❌ 输入无效，请输入数字1-8")
            input("按回车键继续...")  # 等待用户确认
        except Exception as e:
            print(f"❌ 发生错误: {e}")
            input("按回车键继续...")  # 等待用户确认
