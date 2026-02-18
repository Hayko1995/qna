# QnA System

A Question and Answer system with RAG capabilities and Polling notifications.

## 🚀 Installation

This project uses [Poetry](https://python-poetry.org/) for dependency management.

1.  **Install Dependencies**:
    ```bash
    poetry install
    ```

2.  **Run the Application**:
    ```bash
    poetry run uvicorn main:app --reload
    ```
    The server will start at `http://127.0.0.1:8000`.

3.  **Run Tests**:
    ```bash
    poetry run pytest
    ```

4.  **Run with Docker**:

    Build the image:
    ```bash
    docker build -t qna .
    ```

    Run the container:
    ```bash
    docker run -p 8000:8000 --env-file .env qna
    ```

    Run tests inside the container:
    ```bash
    docker run --rm qna pytest
    ```

5.  **Run with Kubernetes**:
    Ensure you have a secret for the API key:
    ```bash
    kubectl create secret generic qna-secrets --from-literal=openrouter-key=YOUR_KEY
    ```
    Apply manifests:
    ```bash
    kubectl apply -f k8s/
    ```

## 📖 Usage

### 1. Create a Session
To start interacting with the bot, you first need to create a session.

**Endpoint:** `POST /sessions/`

**Request:**
```json
{
  "user_id": "your_user_id"
}
```

**Response:**
```json
{
  "session_id": "generated_session_uuid",
  "user_id": "your_user_id",
  "status": "active",
  ...
}
```

### 2. Talk with Chatbot
Once you have a `session_id`, you can send messages to the chatbot.

**Endpoint:** `POST /chats/`

**Request:**
```json
{
  "session_id": "your_session_id",
  "text": "Hello, how can you help me?",
  "user_id": "your_user_id"
}
```

**Response:**
```json
{
  "answer": "Hello! I am your AI assistant. How can I help you today?"
}
```

## 📚 API Documentation
You can access the interactive API documentation (Swagger UI) at:
[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
