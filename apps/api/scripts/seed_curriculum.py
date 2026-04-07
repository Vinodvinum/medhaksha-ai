import json
from urllib import error, request

API_BASE = 'http://127.0.0.1:8000'

CURRICULUM = [
    {
        'slug': 'data-analyst',
        'title': 'Data Analyst',
        'description': 'Career-focused Data Analyst track from foundations to business-ready analytics projects.',
        'modules': [
            ('foundations', 'Foundations'),
            ('sql-mastery', 'SQL Mastery'),
            ('python-data-analysis', 'Python for Data Analysis'),
            ('data-visualization', 'Data Visualization'),
            ('business-analysis', 'Business Analysis'),
            ('projects', 'Projects'),
        ],
    },
    {
        'slug': 'data-scientist',
        'title': 'Data Scientist',
        'description': 'Career-focused Data Scientist track with applied statistics, ML, DL, and production pipelines.',
        'modules': [
            ('math-statistics-applied', 'Math & Statistics (Applied)'),
            ('advanced-python', 'Advanced Python'),
            ('eda', 'Exploratory Data Analysis (EDA)'),
            ('machine-learning', 'Machine Learning'),
            ('model-evaluation', 'Model Evaluation'),
            ('deep-learning-basics', 'Deep Learning Basics'),
            ('projects', 'Projects'),
        ],
    },
    {
        'slug': 'ai-engineer',
        'title': 'AI Engineer',
        'description': 'Career-focused AI Engineer track with LLMs, CV, MLOps, and AI system design.',
        'modules': [
            ('programming-dsa-applied', 'Programming & DSA (Applied)'),
            ('ml-dl', 'Machine Learning & Deep Learning'),
            ('nlp-llms', 'NLP & LLMs'),
            ('computer-vision', 'Computer Vision'),
            ('mlops-deployment', 'MLOps & Deployment'),
            ('ai-system-design', 'AI System Design'),
            ('projects', 'Projects'),
        ],
    },
]


def api_get(path: str):
    req = request.Request(f'{API_BASE}{path}', method='GET')
    with request.urlopen(req) as resp:
        return json.loads(resp.read().decode('utf-8'))


def api_post(path: str, payload: dict):
    data = json.dumps(payload).encode('utf-8')
    req = request.Request(
        f'{API_BASE}{path}',
        data=data,
        method='POST',
        headers={'Content-Type': 'application/json', 'Accept': 'application/json'},
    )
    with request.urlopen(req) as resp:
        return json.loads(resp.read().decode('utf-8'))


def ensure_course(course: dict):
    existing = api_get('/api/courses/courses')
    for item in existing:
        if item['slug'] == course['slug']:
            return item

    return api_post(
        '/api/courses/courses',
        {
            'slug': course['slug'],
            'title': course['title'],
            'description': course['description'],
        },
    )


def ensure_module(course_id: int, module_slug: str, module_title: str, index: int):
    existing = api_get(f'/api/courses/courses/{course_id}/modules')
    for item in existing:
        if item['slug'] == module_slug:
            return item

    return api_post(
        '/api/courses/modules',
        {
            'course_id': course_id,
            'slug': module_slug,
            'title': module_title,
            'description': f'{module_title} module with practical lessons and exercises.',
            'order_index': index,
        },
    )


def ensure_lesson(module_id: int, module_title: str):
    existing = api_get(f'/api/courses/modules/{module_id}/lessons')
    default_slug = 'overview'
    for item in existing:
        if item['slug'] == default_slug:
            return item

    return api_post(
        '/api/courses/lessons',
        {
            'module_id': module_id,
            'slug': default_slug,
            'title': f'{module_title} Overview',
            'content_md': (
                f'This lesson introduces {module_title}. '\
                'You will learn concepts, practice with code, and prepare for mini projects.'
            ),
            'lesson_type': 'tutorial',
            'order_index': 1,
        },
    )


def main():
    try:
        for course in CURRICULUM:
            created_course = ensure_course(course)
            for i, (module_slug, module_title) in enumerate(course['modules'], start=1):
                created_module = ensure_module(created_course['id'], module_slug, module_title, i)
                ensure_lesson(created_module['id'], module_title)
        print('Curriculum seeded successfully.')
    except error.HTTPError as http_error:
        body = http_error.read().decode('utf-8', errors='replace')
        print(f'HTTP error: {http_error.code} {http_error.reason} -> {body}')
        raise
    except Exception as exc:  # noqa: BLE001
        print(f'Failed to seed curriculum: {exc}')
        raise


if __name__ == '__main__':
    main()
