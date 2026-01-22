"""
Interview Question Generator Service

Provides two modes:
1. Template-based generation: Uses pre-written questions for common roles
2. AI-based generation: Placeholder for future LLM API integration
"""

import logging
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)


# Template-based question bank for common roles
QUESTION_TEMPLATES = {
    "Backend Engineer": {
        "technical": {
            "easy": [
                {
                    "question_text": "What is the difference between GET and POST HTTP methods?",
                    "question_type": "technical",
                    "difficulty": "easy",
                    "suggested_topic": "HTTP Methods"
                },
                {
                    "question_text": "Explain the concept of RESTful APIs.",
                    "question_type": "technical",
                    "difficulty": "easy",
                    "suggested_topic": "REST APIs"
                },
                {
                    "question_text": "What is a database index and when would you use one?",
                    "question_type": "technical",
                    "difficulty": "easy",
                    "suggested_topic": "Database Optimization"
                },
                {
                    "question_text": "Describe the MVC architecture pattern.",
                    "question_type": "technical",
                    "difficulty": "easy",
                    "suggested_topic": "Software Architecture"
                }
            ],
            "medium": [
                {
                    "question_text": "How would you handle database transactions in a distributed system?",
                    "question_type": "technical",
                    "difficulty": "medium",
                    "suggested_topic": "Distributed Systems"
                },
                {
                    "question_text": "Explain the difference between SQL and NoSQL databases. When would you choose one over the other?",
                    "question_type": "technical",
                    "difficulty": "medium",
                    "suggested_topic": "Database Design"
                },
                {
                    "question_text": "What is an API gateway and what problems does it solve?",
                    "question_type": "technical",
                    "difficulty": "medium",
                    "suggested_topic": "Microservices"
                },
                {
                    "question_text": "How do you ensure data consistency across multiple services?",
                    "question_type": "technical",
                    "difficulty": "medium",
                    "suggested_topic": "Data Consistency"
                }
            ],
            "hard": [
                {
                    "question_text": "Design a rate limiter for a public API. How would you handle distributed rate limiting?",
                    "question_type": "technical",
                    "difficulty": "hard",
                    "suggested_topic": "System Design"
                },
                {
                    "question_text": "How would you implement a scalable real-time notification system?",
                    "question_type": "technical",
                    "difficulty": "hard",
                    "suggested_topic": "System Design"
                },
                {
                    "question_text": "Explain CAP theorem and how it affects your database choices in a microservices architecture.",
                    "question_type": "technical",
                    "difficulty": "hard",
                    "suggested_topic": "Distributed Systems Theory"
                }
            ]
        },
        "behavioral": {
            "easy": [
                {
                    "question_text": "Tell me about a time you had to learn a new technology quickly.",
                    "question_type": "behavioral",
                    "difficulty": "easy",
                    "suggested_topic": "Adaptability"
                },
                {
                    "question_text": "Describe a bug you fixed recently. How did you approach it?",
                    "question_type": "behavioral",
                    "difficulty": "easy",
                    "suggested_topic": "Problem Solving"
                }
            ],
            "medium": [
                {
                    "question_text": "Tell me about a time you had a disagreement with a team member about a technical decision.",
                    "question_type": "behavioral",
                    "difficulty": "medium",
                    "suggested_topic": "Conflict Resolution"
                },
                {
                    "question_text": "Describe a situation where you had to make a critical decision with incomplete information.",
                    "question_type": "behavioral",
                    "difficulty": "medium",
                    "suggested_topic": "Decision Making"
                }
            ],
            "hard": [
                {
                    "question_text": "Tell me about a time your technical solution failed in production. How did you handle it?",
                    "question_type": "behavioral",
                    "difficulty": "hard",
                    "suggested_topic": "Crisis Management"
                },
                {
                    "question_text": "Describe a situation where you had to lead a major technical migration.",
                    "question_type": "behavioral",
                    "difficulty": "hard",
                    "suggested_topic": "Leadership"
                }
            ]
        }
    },
    "Frontend Engineer": {
        "technical": {
            "easy": [
                {
                    "question_text": "What is the difference between `let`, `const`, and `var` in JavaScript?",
                    "question_type": "technical",
                    "difficulty": "easy",
                    "suggested_topic": "JavaScript Fundamentals"
                },
                {
                    "question_text": "Explain the box model in CSS.",
                    "question_type": "technical",
                    "difficulty": "easy",
                    "suggested_topic": "CSS"
                },
                {
                    "question_text": "What is a React component and how would you create one?",
                    "question_type": "technical",
                    "difficulty": "easy",
                    "suggested_topic": "React Basics"
                }
            ],
            "medium": [
                {
                    "question_text": "Explain the virtual DOM and how React uses it for performance optimization.",
                    "question_type": "technical",
                    "difficulty": "medium",
                    "suggested_topic": "React Internals"
                },
                {
                    "question_text": "How do you manage state in a large React application?",
                    "question_type": "technical",
                    "difficulty": "medium",
                    "suggested_topic": "State Management"
                },
                {
                    "question_text": "What are React hooks and why were they introduced?",
                    "question_type": "technical",
                    "difficulty": "medium",
                    "suggested_topic": "React Hooks"
                }
            ],
            "hard": [
                {
                    "question_text": "Design a frontend architecture for a dashboard with real-time data updates.",
                    "question_type": "technical",
                    "difficulty": "hard",
                    "suggested_topic": "System Design"
                },
                {
                    "question_text": "How would you optimize the rendering performance of a list with 10,000+ items?",
                    "question_type": "technical",
                    "difficulty": "hard",
                    "suggested_topic": "Performance Optimization"
                }
            ]
        },
        "behavioral": {
            "easy": [
                {
                    "question_text": "How do you stay updated with the latest frontend technologies?",
                    "question_type": "behavioral",
                    "difficulty": "easy",
                    "suggested_topic": "Continuous Learning"
                },
                {
                    "question_text": "Tell me about a challenging UI bug you fixed.",
                    "question_type": "behavioral",
                    "difficulty": "easy",
                    "suggested_topic": "Problem Solving"
                }
            ],
            "medium": [
                {
                    "question_text": "Describe a time you had to balance perfect UX with tight deadlines.",
                    "question_type": "behavioral",
                    "difficulty": "medium",
                    "suggested_topic": "Time Management"
                },
                {
                    "question_text": "How do you approach designing for accessibility?",
                    "question_type": "behavioral",
                    "difficulty": "medium",
                    "suggested_topic": "Inclusive Design"
                }
            ],
            "hard": [
                {
                    "question_text": "Tell me about a time you had to advocate for better frontend practices in your team.",
                    "question_type": "behavioral",
                    "difficulty": "hard",
                    "suggested_topic": "Technical Leadership"
                }
            ]
        }
    },
    "Data Scientist": {
        "technical": {
            "easy": [
                {
                    "question_text": "Explain the difference between supervised and unsupervised learning.",
                    "question_type": "technical",
                    "difficulty": "easy",
                    "suggested_topic": "Machine Learning Basics"
                },
                {
                    "question_text": "What is the purpose of train-test split?",
                    "question_type": "technical",
                    "difficulty": "easy",
                    "suggested_topic": "Model Evaluation"
                },
                {
                    "question_text": "What is overfitting in machine learning?",
                    "question_type": "technical",
                    "difficulty": "easy",
                    "suggested_topic": "Model Training"
                }
            ],
            "medium": [
                {
                    "question_text": "How would you handle missing data in a dataset?",
                    "question_type": "technical",
                    "difficulty": "medium",
                    "suggested_topic": "Data Preprocessing"
                },
                {
                    "question_text": "Explain the bias-variance tradeoff.",
                    "question_type": "technical",
                    "difficulty": "medium",
                    "suggested_topic": "Model Theory"
                },
                {
                    "question_text": "What metrics would you use to evaluate a classification model?",
                    "question_type": "technical",
                    "difficulty": "medium",
                    "suggested_topic": "Model Evaluation"
                }
            ],
            "hard": [
                {
                    "question_text": "How would you design an A/B testing framework for a large-scale web application?",
                    "question_type": "technical",
                    "difficulty": "hard",
                    "suggested_topic": "Experimental Design"
                },
                {
                    "question_text": "Explain how you would build a recommendation system from scratch.",
                    "question_type": "technical",
                    "difficulty": "hard",
                    "suggested_topic": "System Design"
                }
            ]
        },
        "behavioral": {
            "easy": [
                {
                    "question_text": "Tell me about a data science project you're proud of.",
                    "question_type": "behavioral",
                    "difficulty": "easy",
                    "suggested_topic": "Project Experience"
                },
                {
                    "question_text": "How do you explain complex technical concepts to non-technical stakeholders?",
                    "question_type": "behavioral",
                    "difficulty": "easy",
                    "suggested_topic": "Communication"
                }
            ],
            "medium": [
                {
                    "question_text": "Describe a time your model didn't perform as expected in production. What did you do?",
                    "question_type": "behavioral",
                    "difficulty": "medium",
                    "suggested_topic": "Problem Solving"
                },
                {
                    "question_text": "How do you prioritize multiple data science projects with competing deadlines?",
                    "question_type": "behavioral",
                    "difficulty": "medium",
                    "suggested_topic": "Prioritization"
                }
            ],
            "hard": [
                {
                    "question_text": "Tell me about a time you had to convince stakeholders to trust your model's recommendations.",
                    "question_type": "behavioral",
                    "difficulty": "hard",
                    "suggested_topic": "Influence & Persuasion"
                }
            ]
        }
    },
    "Full Stack Developer": {
        "technical": {
            "easy": [
                {
                    "question_text": "What is the difference between SQL and NoSQL databases?",
                    "question_type": "technical",
                    "difficulty": "easy",
                    "suggested_topic": "Databases"
                },
                {
                    "question_text": "Explain how authentication works in web applications.",
                    "question_type": "technical",
                    "difficulty": "easy",
                    "suggested_topic": "Security"
                },
                {
                    "question_text": "What is CORS and why is it needed?",
                    "question_type": "technical",
                    "difficulty": "easy",
                    "suggested_topic": "Web Security"
                }
            ],
            "medium": [
                {
                    "question_text": "How would you design the database schema for an e-commerce application?",
                    "question_type": "technical",
                    "difficulty": "medium",
                    "suggested_topic": "Database Design"
                },
                {
                    "question_text": "Explain how you would implement real-time features in a web application.",
                    "question_type": "technical",
                    "difficulty": "medium",
                    "suggested_topic": "WebSockets"
                }
            ],
            "hard": [
                {
                    "question_text": "Design a scalable architecture for a social media platform.",
                    "question_type": "technical",
                    "difficulty": "hard",
                    "suggested_topic": "System Design"
                }
            ]
        },
        "behavioral": {
            "easy": [
                {
                    "question_text": "How do you manage working on both frontend and backend tasks?",
                    "question_type": "behavioral",
                    "difficulty": "easy",
                    "suggested_topic": "Task Management"
                }
            ],
            "medium": [
                {
                    "question_text": "Describe a situation where you had to make trade-offs between frontend and backend requirements.",
                    "question_type": "behavioral",
                    "difficulty": "medium",
                    "suggested_topic": "Decision Making"
                }
            ],
            "hard": [
                {
                    "question_text": "Tell me about a time you led a full-stack project from conception to deployment.",
                    "question_type": "behavioral",
                    "difficulty": "hard",
                    "suggested_topic": "Project Leadership"
                }
            ]
        }
    }
}


def generate_questions_template_based(
    role_title: str,
    question_type: str,
    difficulty: str
) -> List[Dict]:
    """
    Generate interview questions using template-based approach.

    Args:
        role_title: Job role title (e.g., "Backend Engineer")
        question_type: 'behavioral', 'technical', or 'mixed'
        difficulty: 'easy', 'medium', 'hard', or 'mixed'

    Returns:
        List of question dictionaries
    """
    # Normalize role title
    role_key = role_title.strip()

    # Check if we have templates for this role
    if role_key not in QUESTION_TEMPLATES:
        # Fallback to generic questions if role not found
        logger.warning(f"No template questions found for role: {role_title}. Using Backend Engineer as fallback.")
        role_key = "Backend Engineer"

    role_questions = QUESTION_TEMPLATES[role_key]
    questions = []

    # Determine which question types to include
    if question_type == "mixed":
        types_to_include = ["technical", "behavioral"]
    else:
        types_to_include = [question_type]

    # Determine which difficulties to include
    if difficulty == "mixed":
        difficulties_to_include = ["easy", "medium", "hard"]
    else:
        difficulties_to_include = [difficulty]

    # Collect questions based on type and difficulty
    for q_type in types_to_include:
        if q_type not in role_questions:
            continue

        for diff in difficulties_to_include:
            if diff not in role_questions[q_type]:
                continue

            questions.extend(role_questions[q_type][diff])

    # Limit to 10 questions maximum
    if len(questions) > 10:
        questions = questions[:10]

    return questions


def format_prompt_for_ai(
    role_title: str,
    skills_focused: List[str],
    question_type: str,
    difficulty: str
) -> str:
    """
    Format a prompt for an AI LLM to generate interview questions.

    This is a placeholder function that demonstrates how you would format
    a prompt for a real LLM API (like OpenAI's GPT-4, Claude, etc.).

    Args:
        role_title: Job role title
        skills_focused: List of skills to focus on
        question_type: 'behavioral', 'technical', or 'mixed'
        difficulty: 'easy', 'medium', 'hard', or 'mixed'

    Returns:
        Formatted prompt string
    """
    skills_str = ", ".join(skills_focused) if skills_focused else "general skills"

    prompt = f"""You are an expert interviewer for the role of {role_title}.

Generate 8-10 interview questions focusing on these skills: {skills_str}

Requirements:
- Question Type: {question_type}
- Difficulty Level: {difficulty}
- Each question should include:
  1. The question text
  2. The type (behavioral or technical)
  3. Difficulty level (easy/medium/hard)
  4. Suggested topic/category

Format each question as a JSON object with these fields:
{{
    "question_text": "Your question here",
    "question_type": "technical/behavioral",
    "difficulty": "easy/medium/hard",
    "suggested_topic": "Topic name"
}}

Return only the JSON array of questions, nothing else."""

    return prompt


def generate_questions_ai_mock(
    role_title: str,
    skills_focused: List[str],
    question_type: str,
    difficulty: str
) -> List[Dict]:
    """
    Mock AI-based question generator.

    This is a placeholder that simulates AI-generated questions.
    In production, you would replace this with an actual LLM API call.

    Args:
        role_title: Job role title
        skills_focused: List of skills to focus on
        question_type: 'behavioral', 'technical', or 'mixed'
        difficulty: 'easy', 'medium', 'hard', or 'mixed'

    Returns:
        List of question dictionaries
    """
    # For now, just use template-based generation as a fallback
    # In the future, this would call an actual LLM API
    logger.info(f"Mock AI generation for role: {role_title}, skills: {skills_focused}")

    questions = generate_questions_template_based(role_title, question_type, difficulty)

    # Add a note that these were generated via "AI" (mock)
    for question in questions:
        question["generated_by"] = "AI Mock"

    return questions


def generate_interview_questions(
    role_title: str,
    skills_focused: List[str],
    question_type: str,
    difficulty: str,
    use_ai: bool = False
) -> List[Dict]:
    """
    Main function to generate interview questions.

    Args:
        role_title: Job role title
        skills_focused: List of skills to focus on
        question_type: 'behavioral', 'technical', or 'mixed'
        difficulty: 'easy', 'medium', 'hard', or 'mixed'
        use_ai: Whether to use AI generation (currently uses mock)

    Returns:
        List of question dictionaries
    """
    if use_ai:
        questions = generate_questions_ai_mock(role_title, skills_focused, question_type, difficulty)
    else:
        questions = generate_questions_template_based(role_title, question_type, difficulty)

    logger.info(f"Generated {len(questions)} questions for role: {role_title}")
    return questions
