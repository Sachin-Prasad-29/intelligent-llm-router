
EVALUATION_DATASET = [
    # SIMPLE
    {
        "query": "Hello, how are you?",
        "expected_complexity": "SIMPLE",
        "expected_task_type": "GREETING",
    },
    {
        "query": "What is Docker?",
        "expected_complexity": "SIMPLE",
        "expected_task_type": "GENERAL_QA",
    },
    {
        "query": "What does HTTP 404 mean?",
        "expected_complexity": "SIMPLE",
        "expected_task_type": "GENERAL_QA",
    },
    {
        "query": "Write a Python function to add two numbers.",
        "expected_complexity": "SIMPLE",
        "expected_task_type": "CODE_GENERATION",
    },
    {
        "query": "What is a primary key in SQL?",
        "expected_complexity": "SIMPLE",
        "expected_task_type": "GENERAL_QA",
    },

    # MEDIUM
    {
        "query": "Explain how Redis caching works with an example.",
        "expected_complexity": "MEDIUM",
        "expected_task_type": "TECHNICAL_EXPLANATION",
    },
    {
        "query": "Compare PostgreSQL and MongoDB for a web application.",
        "expected_complexity": "MEDIUM",
        "expected_task_type": "COMPARISON",
    },
    {
        "query": "Write a FastAPI endpoint with request validation.",
        "expected_complexity": "MEDIUM",
        "expected_task_type": "CODE_GENERATION",
    },
    {
        "query": "Explain how Kafka consumer groups distribute messages.",
        "expected_complexity": "MEDIUM",
        "expected_task_type": "TECHNICAL_EXPLANATION",
    },
    {
        "query": "Explain how JWT authentication works in Node.js.",
        "expected_complexity": "MEDIUM",
        "expected_task_type": "TECHNICAL_EXPLANATION",
    },
    {
        "query": "What is the difference between Redis and Memcached?",
        "expected_complexity": "MEDIUM",
        "expected_task_type": "COMPARISON",
    },

    # COMPLEX
    {
        "query": "Design a distributed notification system using Kafka, Redis and PostgreSQL with retries and failure recovery.",
        "expected_complexity": "COMPLEX",
        "expected_task_type": "SYSTEM_DESIGN",
    },
    {
        "query": "Design a highly available URL shortener supporting millions of requests.",
        "expected_complexity": "COMPLEX",
        "expected_task_type": "SYSTEM_DESIGN",
    },
    {
        "query": "Debug a production memory leak in a Node.js microservice and explain how to identify its root cause.",
        "expected_complexity": "COMPLEX",
        "expected_task_type": "DEBUGGING",
    },
    {
        "query": "Explain Redis replication, persistence, eviction policies and failover in a production environment.",
        "expected_complexity": "COMPLEX",
        "expected_task_type": "TECHNICAL_EXPLANATION",
    },
    {
        "query": "Design a distributed job scheduler with retries, concurrency control and fault tolerance.",
        "expected_complexity": "COMPLEX",
        "expected_task_type": "SYSTEM_DESIGN",
    },
    {
        "query": "Compare Kafka and RabbitMQ in terms of architecture, delivery guarantees, ordering and scalability.",
        "expected_complexity": "COMPLEX",
        "expected_task_type": "COMPARISON",
    },
]
