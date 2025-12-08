from utils.input_utils import get_valid_problem_count, get_student_id
from utils.display_utils import display_problems
from generators.problem_generator import generate_mixed_problems
from models.operation_base import OperationBase
import os


def student_select_homework(homework_manager):
    """学生选择要完成的作业"""
    homework_list = homework_manager.get_available_homework_list()

    if not homework_list:
        print("❌ 目前没有可用的作业")
        input("按回车键继续...")  # 新增：等待用户确认
        return None

    print(f"\n发现有 {len(homework_list)} 份作业：")
    print("-" * 60)

    for i, homework in enumerate(homework_list, 1):
        deadline_info = (
            f"截止: {homework['deadline']}" if homework["deadline"] else "无截止时间"
        )
        print(f"{i}. 作业ID: {homework['id']}")
        print(f"   题目数量: {homework['problem_count']}")
        print(f"   创建时间: {homework['created_at']}")
        print(f"   {deadline_info}")
        print()

    while True:
        try:
            choice = int(
                input(f"请选择要完成的作业 (1-{len(homework_list)})，输入0返回: ")
            )
            if choice == 0:
                return None
            elif 1 <= choice <= len(homework_list):
                return homework_list[choice - 1]
            else:
                print("❌ 无效选择，请重新输入")
                input("按回车键继续...")  # 等待用户确认
        except ValueError:
            print("❌ 输入无效，请输入数字")
            input("按回车键继续...")  # 等待用户确认


def student_do_homework(problem_manager, homework_manager):
    """学生完成老师布置的作业"""
    os.system("cls" if os.name == "nt" else "clear")  # 清屏
    print("\n" + "=" * 50)
    print("👨‍🎓 完成老师布置的作业")
    print("=" * 50)

    student_id = get_student_id()

    # 选择作业
    homework_data = student_select_homework(homework_manager)
    if not homework_data:
        return

    homework_id = homework_data["id"]
    problems = homework_data["problems"]
    deadline = homework_data.get("deadline")

    print(f"\n📋 作业: {homework_id}")
    print(f"题目数量: {len(problems)}")
    print(f"创建时间: {homework_data['created_at']}")
    if deadline:
        print(f"⏰ 截止时间: {deadline}")

    # 显示题目（不带答案）
    display_problems(problems, show_answers=False)

    # 学生答题
    print("\n请开始答题：")
    answers = {}

    for i, problem in enumerate(problems):
        problem_text = problem.split("=")[0] + "="
        while True:
            try:
                answer = input(f"{i + 1}. {problem_text} ").strip()
                if answer:
                    # 验证输入是否为数字
                    int(answer)  # 如果转换失败会抛出ValueError
                    answers[str(i)] = answer
                    break
                else:
                    print("⚠️  答案不能为空，请重新输入")
            except ValueError:
                print("⚠️  请输入有效的数字")

    # 提交答案
    print("\n是否提交答案？")
    confirm = input("请输入 yes 确认提交，其他输入将取消提交: ").lower().strip()
    if confirm in ["yes", "y", "是"]:
        if homework_manager.save_answers(homework_id, answers, student_id):
            print("✅ 答案已提交，请等待老师批改")
        else:
            print("❌ 提交失败，请重试")
            input("按回车键继续...")
    else:
        print("❌ 已取消提交")
        input("按回车键继续...")


def student_practice(problem_manager):
    """学生自主练习"""
    os.system("cls" if os.name == "nt" else "clear")  # 清屏
    print("\n" + "=" * 50)
    print("👨‍🎓 自主练习")
    print("=" * 50)

    print("请选择练习题目来源：")
    print("1. 系统随机生成")
    print("2. 从题库中抽取")

    try:
        source_choice = int(input("请选择（1-2）："))
    except ValueError:
        source_choice = 1  # 默认选择系统生成

    # 生成练习题
    count = get_valid_problem_count()

    if source_choice == 2:
        # 从题库中抽取
        operation_base = OperationBase()
        operations = operation_base.get_random_operations(count)
        problems = [str(op) for op in operations]
    else:
        # 系统随机生成
        problems = generate_mixed_problems(count)

    print("\n练习题目：")
    display_problems(problems, show_answers=False)

    # 学生答题
    print("\n请开始答题：")
    answers = {}
    correct_count = 0

    for i, problem in enumerate(problems):
        problem_text = problem.split("=")[0] + "="
        correct_answer = int(problem.split("=")[1].strip())

        while True:
            try:
                answer = input(f"{i + 1}. {problem_text} ").strip()
                if answer:
                    student_answer = int(answer)
                    answers[str(i)] = student_answer

                    # 自主练习立即反馈
                    if student_answer == correct_answer:
                        print("   ✅ 正确！")
                        correct_count += 1
                    else:
                        print(f"   ❌ 错误，正确答案是: {correct_answer}")
                    break
                else:
                    print("⚠️  答案不能为空，请重新输入")
            except ValueError:
                print("⚠️  请输入有效的数字")

    # 显示练习结果
    print("\n📊 练习完成！")
    print(f"得分: {correct_count}/{len(problems)}")

    if correct_count == len(problems):
        print("🎉 太棒了！全部答对了！")
    elif correct_count >= len(problems) * 0.8:
        print("👍 做得很好！")
    elif correct_count >= len(problems) * 0.6:
        print("💪 还不错，继续加油！")
    else:
        print("📚 需要多加练习哦！")


def student_view_grades(homework_manager):
    """学生查看成绩"""
    os.system("cls" if os.name == "nt" else "clear")  # 清屏
    print("\n" + "=" * 50)
    print("👨‍🎓 查看我的成绩")
    print("=" * 50)

    student_id = get_student_id()
    grades = homework_manager.load_student_grades(student_id)

    if not grades:
        print("暂无成绩记录")
        input("按回车键继续...")  # 新增：等待用户确认
        return

    print(f"学号: {student_id}")
    print(f"作业数量: {len(grades)}")
    print("\n成绩详情:")
    print("-" * 40)

    for homework_id, grade_data in grades.items():
        score = grade_data["grade_data"]["score"]
        total = grade_data["grade_data"]["total"]
        percentage = grade_data["grade_data"].get("percentage", (score / total) * 100)
        graded_at = grade_data["graded_at"]
        grading_method = grade_data["grade_data"].get("grading_method", "unknown")
        method_text = "手动批改" if grading_method == "manual" else "自动批改"

        print(
            f"📋 {homework_id}: {score}/{total} ({percentage:.1f}%) - {method_text} - {graded_at}"
        )


def student_export_to_excel(homework_manager, student_id):
    """学生导出自己的作业和成绩到Excel"""
    try:
        import pandas as pd
        import os
        from datetime import datetime

        os.system("cls" if os.name == "nt" else "clear")  # 清屏
        print("\n" + "=" * 50)
        print("📤 导出到Excel")
        print("=" * 50)

        # 创建导出目录
        export_dir = "exports"
        if not os.path.exists(export_dir):
            os.makedirs(export_dir)

        # 导出个人成绩数据
        all_grades = homework_manager.load_all_grades()
        personal_grades = []

        for grade_key, grade_data in all_grades.items():
            if grade_data["student_id"] == student_id:
                personal_grades.append(
                    {
                        "作业ID": grade_data["homework_id"],
                        "学生ID": grade_data["student_id"],
                        "得分": grade_data["grade_data"]["score"],
                        "总分": grade_data["grade_data"]["total"],
                        "百分比": f"{grade_data['grade_data']['percentage']:.1f}%",
                        "批改方式": "手动"
                        if grade_data["grade_data"]["grading_method"] == "manual"
                        else "自动",
                        "批改时间": grade_data["graded_at"],
                    }
                )

        if personal_grades:
            df_grades = pd.DataFrame(personal_grades)
            grades_filename = f"{export_dir}/个人成绩_{student_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            df_grades.to_excel(grades_filename, index=False)
            print(f"✅ 个人成绩已导出到: {grades_filename}")
        else:
            print("❌ 没有个人成绩数据可导出")

        # 导出个人提交的作业答案
        all_answers = homework_manager.load_all_answers()
        personal_answers = []

        for answer_key, answer_data in all_answers.items():
            if answer_data["student_id"] == student_id:
                personal_answers.append(
                    {
                        "作业ID": answer_data["homework_id"],
                        "学生ID": answer_data["student_id"],
                        "提交时间": answer_data["submitted_at"],
                        "答案详情": str(answer_data["answers"]),
                    }
                )

        if personal_answers:
            df_answers = pd.DataFrame(personal_answers)
            answers_filename = f"{export_dir}/个人答案_{student_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            df_answers.to_excel(answers_filename, index=False)
            print(f"✅ 个人答案已导出到: {answers_filename}")
        else:
            print("❌ 没有个人答案数据可导出")
        input("按回车键继续...")

    except ImportError:
        print("❌ 未安装pandas库，无法导出到Excel。请运行: pip install pandas openpyxl")
        input("按回车键继续...")
    except Exception as e:
        print(f"❌ 导出过程中发生错误: {e}")
        input("按回车键继续...")


def student_view_available_homework(homework_manager):
    """学生查看可做的作业"""
    os.system("cls" if os.name == "nt" else "clear")  # 清屏
    print("\n" + "=" * 50)
    print("📋 可做的作业")
    print("=" * 50)

    homework_list = homework_manager.get_available_homework_list()

    if not homework_list:
        print("❌ 目前没有可用的作业")
        return

    print(f"\n发现有 {len(homework_list)} 份作业：")
    print("-" * 60)

    for i, homework in enumerate(homework_list, 1):
        deadline_info = (
            f"截止: {homework['deadline']}" if homework["deadline"] else "无截止时间"
        )
        print(f"{i}. 作业ID: {homework['id']}")
        print(f"   题目数量: {homework['problem_count']}")
        print(f"   创建时间: {homework['created_at']}")
        print(f"   {deadline_info}")
        print()


def student_mode(problem_manager, homework_manager):
    """学生主菜单"""
    student_id = get_student_id()

    while True:
        os.system("cls" if os.name == "nt" else "clear")  # 清屏
        print("\n" + "=" * 50)
        print("👨‍🎓 学生模式")
        print("=" * 50)
        print("1. 查看可做的作业")
        print("2. 做作业")
        print("3. 查看成绩")
        print("4. 导出个人数据到Excel")
        print("5. 返回主菜单")

        try:
            choice = int(input("请选择操作（1-5）："))

            if choice == 1:
                student_view_available_homework(homework_manager)
            elif choice == 2:
                student_do_homework(homework_manager, student_id)
            elif choice == 3:
                student_view_grades(homework_manager, student_id)
            elif choice == 4:
                student_export_to_excel(homework_manager, student_id)
            elif choice == 5:
                break
            else:
                print("❌ 无效选择，请输入1-5")
                input("按回车键继续...")  # 等待用户确认

        except ValueError:
            print("❌ 输入无效，请输入数字1-5")
            input("按回车键继续...")  # 等待用户确认
        except Exception as e:
            print(f"❌ 发生错误: {e}")
            input("按回车键继续...")  # 等待用户确认
