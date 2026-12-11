
import chromadb


client = chromadb.PersistentClient(path="./chroma_data")

collection = client.get_or_create_collection(
    name="routing_examples",
    metadata={"hnsw:space": "cosine"}
)


EXAMPLES = [
    # SIMPLE
    (
        "Hello, how are you?",
        "SIMPLE",
        "GREETING"
    ),
    (
        "Good morning!",
        "SIMPLE",
        "GREETING"
    ),
    (
        "What is Redis?",
        "SIMPLE",
        "GENERAL_QA"
    ),
    (
        "What is Kafka?",
        "SIMPLE",
        "GENERAL_QA"
    ),
    (
        "What is Python?",
        "SIMPLE",
        "GENERAL_QA"
    ),
    (
        "Write a Python function to reverse a string.",
        "SIMPLE",
        "CODE_GENERATION"
    ),
    (
        "What does HTTP 404 mean?",
        "SIMPLE",
        "GENERAL_QA"
    ),
    (
        "Explain the meaning of an API.",
        "SIMPLE",
        "GENERAL_QA"
    ),

    # MEDIUM
    (
        "Explain how Redis caching works.",
        "MEDIUM",
        "TECHNICAL_EXPLANATION"
    ),
    (
        "Explain Kafka consumer groups.",
        "MEDIUM",
        "TECHNICAL_EXPLANATION"
    ),
    (
        "What is the difference between multiprocessing and multithreading?",
        "MEDIUM",
        "COMPARISON"
    ),
    (
        "Explain how database indexing works.",
        "MEDIUM",
        "TECHNICAL_EXPLANATION"
    ),
    (
        "Explain how JWT authentication works.",
        "MEDIUM",
        "TECHNICAL_EXPLANATION"
    ),
    (
        "Compare PostgreSQL and MongoDB.",
        "MEDIUM",
        "COMPARISON"
    ),
    (
        "Write a FastAPI CRUD endpoint.",
        "MEDIUM",
        "CODE_GENERATION"
    ),
    (
        "Explain how Redis expiration works.",
        "MEDIUM",
        "TECHNICAL_EXPLANATION"
    ),

    # COMPLEX
    (
        "Design a scalable distributed notification system using Kafka and Redis.",
        "COMPLEX",
        "SYSTEM_DESIGN"
    ),
    (
        "Design a fault tolerant microservices architecture with retries and circuit breakers.",
        "COMPLEX",
        "SYSTEM_DESIGN"
    ),
    (
        "Explain Redis persistence, replication, eviction policies and failover in depth.",
        "COMPLEX",
        "TECHNICAL_EXPLANATION"
    ),
    (
        "Debug a distributed transaction failure across multiple microservices.",
        "COMPLEX",
        "DEBUGGING"
    ),
    (
        "Design a highly available URL shortener capable of handling millions of requests.",
        "COMPLEX",
        "SYSTEM_DESIGN"
    ),
    (
        "Compare Kafka and RabbitMQ architectures, delivery guarantees and tradeoffs.",
        "COMPLEX",
        "COMPARISON"
    ),
    (
        "Implement a distributed job scheduler with retries, concurrency control and failure recovery.",
        "COMPLEX",
        "SYSTEM_DESIGN"
    ),
    (
        "Investigate a production performance issue involving PostgreSQL locks and connection pool exhaustion.",
        "COMPLEX",
        "DEBUGGING"
    ),
]


def seed_examples():

    ids = []
    documents = []
    metadatas = []

    for index, (query, complexity, task_type) in enumerate(EXAMPLES):

        ids.append(f"example-{index}")

        documents.append(query)

        metadatas.append({
            "complexity": complexity,
            "task_type": task_type,
        })

    collection.upsert(
        ids=ids,
        documents=documents,
        metadatas=metadatas,
    )

    print(f"Successfully seeded {len(EXAMPLES)} examples.")
    print(f"Total documents: {collection.count()}")


if __name__ == "__main__":
    seed_examples()
