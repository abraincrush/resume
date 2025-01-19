import os
import dashscope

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
