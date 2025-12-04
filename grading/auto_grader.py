# 自动批改函数
def auto_grade_answers(homework_problems, student_answers):
    """自动批改学生答案"""
    correct_count = 0
    total_count = len(homework_problems)
    grade_details = {}
    
    for i, problem in enumerate(homework_problems):
        # 提取正确答案
        correct_answer = int(problem.split('=')[1].strip())
        
        # 获取学生答案
        student_answer_str = student_answers.get(str(i), "未作答")
        
        # 判断是否正确
        try:
            student_answer = int(student_answer_str)
            is_correct = (student_answer == correct_answer)
            if is_correct:
                correct_count += 1
        except (ValueError, TypeError):
            is_correct = False
        
        grade_details[str(i)] = {
            'problem': problem,
            'student_answer': student_answer_str,
            'correct_answer': correct_answer,
            'is_correct': is_correct
        }
    
    score = correct_count
    total = total_count
    
    grade_data = {
        "score": score,
        "total": total,
        "correct_count": correct_count,
        "percentage": (score / total) * 100 if total > 0 else 0,
        "details": grade_details,
        "grading_method": "auto"
    }
    
    return grade_data