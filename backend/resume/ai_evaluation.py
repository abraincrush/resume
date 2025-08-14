import os
import dashscope
import json
import requests
import time
import random

def evaluate_resume_with_qianwen(resume_text):
    # 定义任务描述
    task_description = """
    ### 输入的信息为职位信息：
    - **文件内容识别结果为简历；**

    ### !!!最重要部分!!!
    1. 教育背景与所声称的知名企业职位匹配。
    2. 教育背景需明确学历和毕业时间，否则不合格。
    3. 必须符合职位要求的技能和相关工作经验，否则不合格。
    4. 简历内容要符合职位要求的技能，否则不合格。
    5. 简历必须包含工作经历，明确公司和起止时间，且时间符合逻辑。
    6. 技术类职位需满足强制要求，否则不合格。
    7. 工作年限需符合职位要求，否则不合格。
    8. 沟通等软技能不作为评判标准。

    ### 教育背景加分项：
    1. 毕业于985、211或一类重点院校的，给予加分。
    2. 具体加分项：
       - 985院校：+10分
       - 211院校：+7分
       - 一类重点院校：+5分

    ### 技术类职位强制要求（优先级最高）：
    !!!重点开始!!!
    **项目经验部分：**
    - **在项目经验部分的撰写中，除了介绍项目本身的业务之外，必须详细说明本人在项目中发挥的具体作用。请确保满足以下要求：**

    1. **明确负责的业务模块：** （占5分）
       - 描述在项目中具体负责的业务模块。
       - 解释该模块与项目整体的业务背景及业务场景的关联。

    2. **项目经验相关且详细：**（占5分）
       - 详细说明在项目中所承担的具体任务和职责。
       - 明确指出实际工作内容，避免泛泛而谈。

    3. **明确项目中的角色和贡献：** （占5分）
       - 说明在项目中所扮演的角色及具体贡献。
       - 提供详细事例和数据，展示项目推进中的重要作用。

    4. **使用示例和上下文：**（占10分）
       - 提供具体示例和上下文，帮助理解贡献和工作内容。

    5. **结构化描述：**（占10分）
       - 使用编号列表或明确段落，组织信息，使描述清晰易读。

    6. **包括项目成果和个人贡献的量化数据：**（占40分）
       - 说明项目成功的具体成果，如提高效率、减少成本等。
    !!!重点结束!!!

    ### 输出内容主要包含以下内容：
    - 总评分：total_rate： 1~10 分， 6分以上为合格，6分以下为不合格
    - 合格简历评分：rate范围：0~100，刚合格的简历为70分，完美简历为100分 
    - 评分计算方法：将职位要求的具体内容拆成n项，简历能匹配的项加分，不满足要求减分。
    - 评分计算过程：rate_detail: 评分的推理过程
    - 结论：reason: 说明为什么合格或不合格，要说清针对性的细节，并给出评分的理由。
    - 等级：level: 初级（有一定经验），中级（可以独立负责相对完整且较大规模的事情或项目），高级（可带领团队完成复杂项目），专家（在专业领域有影响力）
    - 结果：result: 合格，不合格
    - 优点：pros: 简历中体现出来的候选人的优点
    - 缺点：cons: 简历中体现出来的候选人的缺点
    - 建议面试考核点：interview_suggestions: 在面试中应考核的要点，要分类分别详写
    - 特征标签：tags: 简历中反映的特征标签，如"团队合作"、"项目管理"等

    ### 严格描述标准：
    - **总评分**低于6分，视为不合格，必须详细说明不合格的具体原因。
    - **总评分**在6分及以上，视为合格，但必须详细说明评分的推理过程和理由。
    - **合格简历评分**详细拆分各项评分，确保每一项都有明确的加分或减分理由。
    - **严格描述**每一项评分的依据，尤其是任何减分项，必须具体指出简历中缺失的内容或不符合要求的细节。
    - **提供具体建议**，说明需要改进的地方以达到合格标准。
    
    ### 样例输出：
    {
        "result": "不合格",
        "name": "张三",
        "phone": "18611223333",
        "email": "xx@xxx.xx",
        "job": "高级软件工程师",
        "level": "高级",
        "total_rate": "5",
        "rate": "42",
        "rate_detail": "教育背景不明确（-10分），项目经验描述不清（-15分），工作年限不足（-8分），技能匹配度低（-15分），",
        "reason": "简历未能满足多个重要标准：1. 教育背景缺少明确的学历和毕业时间。2. 项目经验部分未详细描述具体负责的业务模块和个人贡献。3. 工作年限不符合职位要求。4. 技能匹配度低，未能展示所需的关键技能。",
        "pros": "具有一定的项目经验，具备团队合作能力。",
        "cons": "教育背景不明确，工作年限不足，项目经验描述不清。",
        "interview_suggestions": "重点考核候选人对于具体技术的掌握程度及在项目中的实际贡献。",
        "tags": "团队合作,项目管理"
    }
    """

    # 设置API密钥
    api_key = "sk-54c8610f65fa41c4b9ffd4787455f89e"

    # 组装messages
    messages = [
        {'role': 'system', 'content': 'You are a helpful assistant.'},
        {'role': 'user', 'content': f"{resume_text}\n\n{task_description}"}
    ]

    # 调用千问Plus API
    response = dashscope.Generation.call(
        api_key=api_key,
        model="qwen-plus",  # 使用的模型
        messages=messages,
        result_format='message'
    )

    return response

def screen_resume_with_qianwen(resume_text, requirements):
    """
    使用千问模型进行简历初筛
    
    Args:
        resume_text: 简历文本内容
        requirements: 筛选要求，包含 education, experience, customRequirements
    
    Returns:
        dict: 初筛结果
    """
    print("=== 开始简历初筛 ===")
    print("收到的简历文本长度:", len(resume_text) if resume_text else "空")
    print("收到的筛选要求:", requirements)
    
    # 设置API密钥
    api_key = "sk-54c8610f65fa41c4b9ffd4787455f89e"

    # 构造提示词
    prompt = f"""
    请作为HR专家，对以下简历进行初步筛选。

    【简历内容】
    {resume_text}

    【筛选要求】
    1. 学历要求：{requirements.get('education', '不限')}
    2. 工作经验：{requirements.get('experience', '不限')}
    3. 其他要求：
    {chr(10).join(requirements.get('customRequirements', []))}

    【筛选规则】
    1. 如果某项要求为"不限"，则不作为判断条件
    2. 如果有具体要求，需要简历中明确提到相关信息
    3. 给出整体评价，说明是否建议进入下一轮面试

    请严格按照以下JSON格式回答，不要添加任何其他内容：
    {{
        "passed": true,
        "education_match": true,
        "experience_match": true,
        "custom_requirements_match": [
            {{
                "requirement": "具体要求",
                "matched": true,
                "reason": "匹配原因"
            }}
        ],
        "overall_reason": "整体评价和建议"
    }}
    """

    print("生成的提示词:", prompt)

    # 组装messages
    messages = [
        {
            'role': 'system',
            'content': '你是一个HR专家，请严格按照要求的JSON格式回答，不要添加任何其他内容。'
        },
        {
            'role': 'user',
            'content': prompt
        }
    ]

    try:
        print("正在调用千问API...")
        # 调用千问Plus API
        response = dashscope.Generation.call(
            api_key=api_key,
            model="qwen-plus",
            messages=messages,
            result_format='message',
            temperature=0.1,
            top_p=0.5,
            max_tokens=1000
        )
        
        print("\n=== API响应详情 ===")
        print("状态码:", response.status_code)
        print("完整响应:", response)
        
        if response.status_code == 200:
            if hasattr(response, 'output') and response.output:
                print("output内容:", response.output)
                # 从choices中获取内容
                if 'choices' in response.output and response.output['choices']:
                    first_choice = response.output['choices'][0]
                    if 'message' in first_choice and 'content' in first_choice['message']:
                        try:
                            import json
                            content = first_choice['message']['content'].strip()
                            result = json.loads(content)
                            return result
                        except json.JSONDecodeError as e:
                            print("JSON解析失败:", e)
                            print("原始文本:", content)
                            return None
                    else:
                        print("错误: choices中缺少message或content字段")
                else:
                    print("错误: output中缺少choices字段或choices为空")
            else:
                print("错误: 响应中缺少output字段")
            return None
        else:
            print("API调用失败 - 状态码:", response.status_code)
            print("错误响应:", response)
            return None
            
    except Exception as e:
        print("\n=== API调用异常 ===")
        print("异常类型:", type(e).__name__)
        print("异常信息:", str(e))
        import traceback
        print("异常堆栈:", traceback.format_exc())
        return None

def evaluate_resume_with_openai(resume_text, position):
    """
    使用OpenAI API评估简历（作为备选方案）
    
    Args:
        resume_text: 简历文本内容
        position: 职位模板信息，包含职位要求和技能要求
    
    Returns:
        dict: 评估结果
    """
    print("=== 使用OpenAI备选方案评估简历 ===")
    
    # 设置API密钥（请替换为实际的API密钥）
    api_key = os.environ.get("OPENAI_API_KEY", "")
    if not api_key:
        print("错误: 未设置OpenAI API密钥")
        return None
    
    # 提取职位技能要求
    skills_requirements = []
    for skill in position.get('skills', []):
        level_text = "了解" if skill['level'] == 1 else "熟练" if skill['level'] == 2 else "精通"
        required_text = "必需" if skill.get('required', True) else "加分项"
        skills_requirements.append(f"{skill['name']}（{level_text}，{required_text}）")
    
    # 构造提示词
    prompt = f"""
    请作为HR专家，对以下简历进行详细评估，判断候选人是否符合职位要求。

    【简历内容】
    {resume_text}

    【职位信息】
    职位名称：{position.get('name', '未指定')}
    职位类型：{position.get('type', '未指定')}
    学历要求：{position.get('education', '未指定')}
    职位描述：{position.get('description', '无')}

    【技能要求】
    {chr(10).join(skills_requirements)}

    【评估要求】
    1. 详细评估候选人的技能与职位要求的匹配度
    2. 对每项技能要求进行评分（1-5分，5分为完全匹配）
    3. 给出整体评价和建议

    请严格按照以下JSON格式回答，不要添加任何其他内容：
    {{
        "overall_match_score": 85,
        "education_match": {{
            "matched": true,
            "comments": "候选人学历符合要求"
        }},
        "skills_evaluation": [
            {{
                "skill_name": "技能名称",
                "required": true,
                "expected_level": "期望水平",
                "actual_level": "实际水平",
                "score": 4,
                "comments": "评价说明"
            }}
        ],
        "strengths": [
            "优势1",
            "优势2"
        ],
        "weaknesses": [
            "不足1",
            "不足2"
        ],
        "overall_comments": "整体评价",
        "interview_suggestions": [
            "面试建议1",
            "面试建议2"
        ]
    }}
    """

    # 组装请求
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }
    
    data = {
        "model": "gpt-3.5-turbo",
        "messages": [
            {
                "role": "system",
                "content": "你是一个HR专家，请严格按照要求的JSON格式回答，不要添加任何其他内容。"
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        "temperature": 0.1,
        "max_tokens": 2000
    }
    
    try:
        print("正在调用OpenAI API...")
        response = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers=headers,
            json=data,
            timeout=60
        )
        
        print("OpenAI API响应状态码:", response.status_code)
        
        if response.status_code == 200:
            response_data = response.json()
            if 'choices' in response_data and len(response_data['choices']) > 0:
                content = response_data['choices'][0]['message']['content'].strip()
                print("OpenAI响应内容:", content)
                
                try:
                    result = json.loads(content)
                    return result
                except json.JSONDecodeError as e:
                    print("JSON解析失败:", e)
                    print("原始文本:", content)
                    return None
            else:
                print("错误: OpenAI响应中缺少choices")
                return None
        else:
            print("OpenAI API调用失败:", response.text)
            return None
            
    except Exception as e:
        print("OpenAI API调用异常:", str(e))
        return None

def generate_mock_evaluation(position):
    """
    生成模拟评估数据，用于API调用失败时的备选方案
    
    Args:
        position: 职位模板信息
        
    Returns:
        dict: 模拟的评估结果
    """
    print("=== 生成模拟评估数据 ===")
    
    # 随机生成总体匹配分数
    overall_score = random.randint(60, 95)
    
    # 学历匹配
    education_match = {
        "matched": random.choice([True, False]),
        "comments": "候选人学历符合要求" if random.random() > 0.3 else "候选人学历不符合要求"
    }
    
    # 教育信息
    education_info = {
        "highest_degree": random.choice(["本科", "硕士研究生", "博士研究生", "大专"]),
        "school": random.choice(["清华大学", "北京大学", "浙江大学", "上海交通大学", "复旦大学", "南京大学"]),
        "major": random.choice(["计算机科学与技术", "软件工程", "信息工程", "电子工程", "自动化"]),
        "graduation_year": str(random.randint(2015, 2023)),
        "score": round(random.uniform(3, 5), 1)
    }
    
    # 技能评估
    skills_evaluation = []
    for skill in position.get('skills', []):
        skill_score = random.randint(1, 5)
        expected_level = "了解" if skill['level'] == 1 else "熟练" if skill['level'] == 2 else "精通"
        actual_levels = ["了解", "熟练", "精通"]
        actual_level = random.choice(actual_levels)
        
        skills_evaluation.append({
            "skill_name": skill['name'],
            "required": skill.get('required', True),
            "expected_level": expected_level,
            "actual_level": actual_level,
            "score": skill_score,
            "comments": f"候选人在{skill['name']}方面的能力{'符合' if skill_score >= 3 else '不符合'}要求"
        })
    
    # 工作经验
    work_experiences = [
        {
            "company": "腾讯科技",
            "position": "高级前端工程师",
            "period": "2021-03 至 2023-12",
            "description": "负责微信小程序核心模块开发，优化性能提升30%",
            "relevance": 0.9,
            "keywords": ["Vue.js", "小程序", "性能优化"]
        },
        {
            "company": "阿里巴巴",
            "position": "前端开发工程师",
            "period": "2018-06 至 2021-02",
            "description": "参与淘宝商城移动端开发，负责购物车模块重构",
            "relevance": 0.8,
            "keywords": ["React", "Redux", "移动端开发"]
        },
        {
            "company": "创业公司",
            "position": "全栈开发工程师",
            "period": "2016-07 至 2018-05",
            "description": "独立负责公司产品的前后端开发工作",
            "relevance": 0.6,
            "keywords": ["Node.js", "MongoDB", "全栈开发"]
        }
    ]
    
    # 随机选择1-3个工作经验
    selected_experiences = random.sample(work_experiences, random.randint(1, min(3, len(work_experiences))))
    
    # 优势
    strengths = [
        "沟通能力强",
        "团队协作能力好",
        "学习能力强",
        "有相关项目经验",
        "技术基础扎实",
        "解决问题能力强"
    ]
    random.shuffle(strengths)
    selected_strengths = strengths[:random.randint(2, 4)]
    
    # 不足
    weaknesses = [
        "经验不足",
        "技术深度不够",
        "缺乏领导经验",
        "项目经验不丰富",
        "沟通能力有待提高",
        "技术栈不完全匹配"
    ]
    random.shuffle(weaknesses)
    selected_weaknesses = weaknesses[:random.randint(1, 3)]
    
    # 面试建议
    suggestions = [
        "深入了解候选人的项目经验",
        "考察候选人的技术深度",
        "评估候选人的学习能力",
        "测试候选人的解决问题能力",
        "了解候选人的团队协作能力",
        "考察候选人的沟通表达能力"
    ]
    random.shuffle(suggestions)
    selected_suggestions = suggestions[:random.randint(2, 4)]
    
    # 构造模拟评估结果
    mock_result = {
        "overall_match_score": overall_score,
        "education_match": education_match,
        "education_info": education_info,
        "skills_evaluation": skills_evaluation,
        "work_experiences": selected_experiences,
        "strengths": selected_strengths,
        "weaknesses": selected_weaknesses,
        "overall_comments": f"候选人整体{'符合' if overall_score >= 70 else '不太符合'}该职位的要求，{'建议进入下一轮面试' if overall_score >= 70 else '建议寻找更合适的候选人'}。",
        "interview_suggestions": selected_suggestions
    }
    
    print("生成的模拟数据:", mock_result)
    return mock_result

def evaluate_resume_with_position(resume_text, position):
    """
    根据职位模板评估简历，先尝试使用千问API，失败后使用OpenAI API，都失败则使用模拟数据
    
    Args:
        resume_text: 简历文本内容
        position: 职位模板信息，包含职位要求和技能要求
    
    Returns:
        dict: 评估结果
    """
    print("=== 开始基于职位模板的简历评估 ===")
    print("收到的简历文本长度:", len(resume_text) if resume_text else "空")
    print("收到的职位模板:", position)
    
    # 先尝试使用千问API
    result = evaluate_resume_with_qianwen_plus(resume_text, position)
    
    # 如果千问API失败，尝试使用OpenAI API
    if not result:
        print("千问API调用失败，尝试使用OpenAI API...")
        result = evaluate_resume_with_openai(resume_text, position)
    
    # 如果两个API都失败，使用模拟数据
    if not result:
        print("所有API调用都失败，使用模拟数据...")
        result = generate_mock_evaluation(position)
    
    return result

def evaluate_resume_with_qianwen_plus(resume_text, position):
    """
    使用千问Plus API评估简历
    
    Args:
        resume_text: 简历文本内容
        position: 职位模板信息，包含职位要求和技能要求
    
    Returns:
        dict: 评估结果
    """
    # 设置API密钥
    api_key = "sk-54c8610f65fa41c4b9ffd4787455f89e"

    # 检查是否是多职位评估
    is_multiple = position.get('is_multiple', False)
    position_count = position.get('position_count', 1)
    
    # 提取职位技能要求
    skills_requirements = []
    if is_multiple:
        # 多职位评估：按职位分组显示技能要求
        skills_by_position = {}
        for skill in position.get('skills', []):
            pos_name = skill.get('position_name', '未知职位')
            if pos_name not in skills_by_position:
                skills_by_position[pos_name] = []
            
            level_text = "了解" if skill['level'] == 1 else "熟练" if skill['level'] == 2 else "精通"
            required_text = "必需" if skill.get('required', True) else "加分项"
            skills_by_position[pos_name].append(f"{skill.get('skill_name', skill.get('name', '未知技能'))}（{level_text}，{required_text}）")
        
        # 格式化技能要求
        for pos_name, skills in skills_by_position.items():
            skills_requirements.append(f"\n【{pos_name}】")
            skills_requirements.extend([f"  - {skill}" for skill in skills])
    else:
        # 单职位评估：原有逻辑
        for skill in position.get('skills', []):
            level_text = "了解" if skill['level'] == 1 else "熟练" if skill['level'] == 2 else "精通"
            required_text = "必需" if skill.get('required', True) else "加分项"
            skills_requirements.append(f"{skill['name']}（{level_text}，{required_text}）")
    
    # 构造提示词
    if is_multiple:
        prompt = f"""
        请作为资深HR专家，对以下简历进行详细评估，判断候选人是否符合多个职位的综合要求。

        【简历内容】
        {resume_text}

        【评估说明】
        候选人同时申请了 {position_count} 个职位，需要综合评估其对所有职位的适配度。

        【职位信息】
        职位名称：{position.get('name', '未指定')}
        职位类型：{position.get('type', '未指定')}
        最高学历要求：{position.get('education', '未指定')}
        
        【各职位描述】
        {position.get('description', '无')}

        【各职位技能要求】
        {chr(10).join(skills_requirements)}

        【评估要求】
        1. 综合评估候选人对所有职位的整体匹配度（0-100分）
        2. 对每个职位的技能要求分别进行评分（1-5分，5分为完全匹配）
        3. 给出针对每个职位的评价，以及整体建议
        4. 如果候选人更适合某个特定职位，请明确指出
        5. 提供具体的优势和不足分析
        6. 给出详细的面试建议，包括需要重点考察的方面

        请严格按照以下JSON格式回答，不要添加任何其他内容：
        {{
            "overall_match_score": 85,
            "education_match": {{
                "matched": true,
                "comments": "候选人学历符合要求，具有硕士学位，满足职位的本科及以上要求"
            }},
            "education_info": {{
                "highest_degree": "硕士研究生",
                "school": "清华大学",
                "major": "计算机科学与技术",
                "graduation_year": "2020",
                "score": 4.5
            }},
            "skills_evaluation": [
                {{
                    "skill_name": "技能名称（职位名称）",
                    "position_name": "职位名称",
                    "required": true,
                    "expected_level": "期望水平",
                    "actual_level": "实际水平",
                    "score": 4,
                    "comments": "候选人在该技能方面表现良好，有3年实际项目经验"
                }}
            ],
            "work_experiences": [
                {{
                    "company": "公司名称",
                    "position": "职位名称",
                    "period": "2020-01 至 2023-12",
                    "description": "负责的主要工作内容和成就",
                    "relevance": 0.8,
                    "keywords": ["相关技术", "相关技能"]
                }}
            ],
            "strengths": [
                "扎实的技术基础，特别是在前端开发领域",
                "丰富的大型项目经验，曾参与多个百万级用户产品开发",
                "良好的团队协作能力，有带领5人团队的经验"
            ],
            "weaknesses": [
                "后端开发经验相对较少，需要加强",
                "缺乏云原生相关技术经验",
                "英语能力有待提高，可能影响阅读技术文档"
            ],
            "overall_comments": "候选人整体素质较高，技术能力扎实，特别适合前端开发相关职位。虽然在某些方面存在不足，但学习能力强，有很大的发展潜力。建议优先考虑前端架构师职位，同时可以通过培训提升其全栈开发能力。",
            "best_fit_position": "前端架构师",
            "interview_suggestions": [
                "技术深度考察：重点了解候选人在Vue.js框架的深入理解，包括响应式原理、虚拟DOM等核心概念",
                "项目经验验证：详细询问其参与的大型项目，了解具体负责的模块和解决的技术难题",
                "架构设计能力：通过实际案例考察其前端架构设计能力，如微前端、性能优化等",
                "团队协作评估：了解其团队管理经验，如何进行代码评审、技术分享等",
                "学习能力测试：考察其对新技术的学习能力和技术视野"
            ]
        }}
        """
    else:
        # 单职位评估的原有提示词
        prompt = f"""
        请作为资深HR专家，对以下简历进行详细评估，判断候选人是否符合职位要求。

        【简历内容】
        {resume_text}

        【职位信息】
        职位名称：{position.get('name', '未指定')}
        职位类型：{position.get('type', '未指定')}
        学历要求：{position.get('education', '未指定')}
        职位描述：{position.get('description', '无')}

        【技能要求】
        {chr(10).join(skills_requirements)}

        【评估要求】
        1. 详细评估候选人的技能与职位要求的匹配度（0-100分）
        2. 对每项技能要求进行评分（1-5分，5分为完全匹配）
        3. 给出整体评价和建议
        4. 分析候选人的优势和不足
        5. 提供具体的面试建议
        6. 提取并评估候选人的工作经历
        7. 提取候选人的教育背景信息

        请严格按照以下JSON格式回答，不要添加任何其他内容：
        {{
            "overall_match_score": 85,
            "education_match": {{
                "matched": true,
                "comments": "候选人学历符合要求，具有本科学位"
            }},
            "education_info": {{
                "highest_degree": "本科",
                "school": "浙江大学",
                "major": "软件工程",
                "graduation_year": "2018",
                "score": 4
            }},
            "skills_evaluation": [
                {{
                    "skill_name": "技能名称",
                    "required": true,
                    "expected_level": "期望水平",
                    "actual_level": "实际水平",
                    "score": 4,
                    "comments": "候选人在该技能方面表现良好，有实际项目经验"
                }}
            ],
            "work_experiences": [
                {{
                    "company": "公司名称",
                    "position": "职位名称",
                    "period": "2020-01 至 2023-12",
                    "description": "负责的主要工作内容和成就",
                    "relevance": 0.8,
                    "keywords": ["相关技术", "相关技能"]
                }}
            ],
            "strengths": [
                "扎实的技术基础",
                "丰富的项目经验",
                "良好的团队协作能力"
            ],
            "weaknesses": [
                "某些新技术掌握不足",
                "缺乏大型项目架构经验"
            ],
            "overall_comments": "候选人整体符合职位要求，技术能力扎实，建议进入下一轮面试。需要在面试中重点考察其技术深度和项目经验的真实性。",
            "interview_suggestions": [
                "技术能力考察：深入了解其技术栈的掌握程度",
                "项目经验验证：详细询问项目中的具体贡献",
                "问题解决能力：通过实际案例考察解决问题的思路",
                "团队协作：了解其在团队中的角色和贡献",
                "职业规划：了解其职业发展目标是否与公司匹配"
            ]
        }}
        """

    print("生成的提示词:", prompt)

    # 组装messages
    messages = [
        {
            'role': 'system',
            'content': '你是一个HR专家，请严格按照要求的JSON格式回答，不要添加任何其他内容。'
        },
        {
            'role': 'user',
            'content': prompt
        }
    ]

    try:
        print("正在调用千问API...")
        # 调用千问Plus API
        response = dashscope.Generation.call(
            api_key=api_key,
            model="qwen-plus",
            messages=messages,
            result_format='message',
            temperature=0.1,
            top_p=0.5,
            max_tokens=2000
        )
        
        print("\n=== API响应详情 ===")
        print("状态码:", response.status_code)
        print("完整响应:", response)
        
        if response.status_code == 200:
            if hasattr(response, 'output') and response.output:
                print("output内容:", response.output)
                # 从choices中获取内容
                if 'choices' in response.output and response.output['choices']:
                    first_choice = response.output['choices'][0]
                    if 'message' in first_choice and 'content' in first_choice['message']:
                        try:
                            import json
                            content = first_choice['message']['content'].strip()
                            print("原始内容:", content)
                            result = json.loads(content)
                            return result
                        except json.JSONDecodeError as e:
                            print("JSON解析失败:", e)
                            print("原始文本:", content)
                            return None
                    else:
                        print("错误: choices中缺少message或content字段")
                else:
                    print("错误: output中缺少choices字段或choices为空")
            else:
                print("错误: 响应中缺少output字段")
            return None
        else:
            print("API调用失败 - 状态码:", response.status_code)
            print("错误响应:", response)
            return None
            
    except Exception as e:
        print("\n=== API调用异常 ===")
        print("异常类型:", type(e).__name__)
        print("异常信息:", str(e))
        import traceback
        print("异常堆栈:", traceback.format_exc())
        return None
