def auto_detect_mode(homework_manager):
    """自动检测模式并提示用户"""
    print("\n" + "=" * 50)
    print("🔍 自动检测模式")
    print("=" * 50)
    
    # 检查是否有未批改的作业
    ungraded_answers = homework_manager.load_ungraded_answers()
    
    # 检查是否有作业
    all_homework = homework_manager.load_all_homework()
    
    # 检查是否有成绩
    all_grades = homework_manager.load_all_grades()
    
    if ungraded_answers:
        print(f"⚠️  发现有 {len(ungraded_answers)} 份未批改的作业")
        print("建议老师进入老师模式进行批改")
        
    if all_homework and not ungraded_answers and not all_grades:
        print("📝 发现有布置的作业，但还没有学生提交")
        print("建议学生进入学生模式完成作业")
        
    if all_grades:
        print("📊 发现已有批改完成的作业")
        print("学生可以查看成绩，老师可以查看统计")
    
    if not all_homework and not ungraded_answers and not all_grades:
        print("🔍 未检测到任何作业或成绩记录")
        print("老师可以创建作业，学生可以进行自主练习")