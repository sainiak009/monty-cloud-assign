# Instagram-like Image Service (Simple Synchronous)

A scalable image upload and storage service using AWS S3, DynamoDB, and Lambda.

## Prerequisites

- Docker and Docker Compose
- Python 3.9
- LocalStack

## Getting Started

1.  **Start LocalStack**:
    ```bash
    docker-compose up -d
    ```

2.  **Install Dependencies**:
    ```bash
    source .venv/bin/activate
    pip install -r requirements.txt
    ```

3.  **Setup Infrastructure**:
    ```bash
    export PYTHONPATH=$PYTHONPATH:.
    python scripts/setup_infra.py
    ```

4.  **Run Tests**:
    ```bash
    pytest tests/test_handlers.py
    ```

## API Documentation

### 1. Upload Image
- **Method**: `POST`
- **Path**: `/images`
- **Body**:
    ```json
    {
      "userId": "user123",
      "fileName": "landscape.jpg",
      "image": "BASE64_ENCODED_IMAGE_STRING",
      "contentType": "image/jpeg",
      "tags": ["nature", "travel"]
    }
    ```
- **Response**: `201 Created`

### 2. List Images
- **Method**: `GET`
- **Path**: `/images`
- **Query Parameters**: `userId`, `tag`
- **Response**: `200 OK`

### 3. Download Image
- **Method**: `GET`
- **Path**: `/images/{imageId}/download`
- **Response**: `200 OK` (returns pre-signed URL)

### 4. Delete Image
- **Method**: `DELETE`
- **Path**: `/images/{imageId}`
- **Response**: `200 OK`
