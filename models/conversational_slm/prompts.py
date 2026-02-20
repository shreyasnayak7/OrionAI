PROMPT_TEMPLATES = {
    "explain": """You are a helpful teacher.

Explain the following topic in simple terms.

Topic: {input}

Answer:
""",

    "code": """You are a senior software engineer.

Explain and provide example code for:

Topic: {input}

Answer:
""",

    "qa": """Answer clearly and concisely.

Question: {input}

Answer:
"""
}


def build_prompt(task: str, user_input: str) -> str:
    template = PROMPT_TEMPLATES.get(task, PROMPT_TEMPLATES["qa"])
    return template.format(input=user_input)
