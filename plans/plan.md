# Implementation Plan - Image Storage Service (Simple Synchronous)

This service supports image upload, metadata storage, listing, downloading, and deleting images using AWS serverless components on LocalStack.

## Architecture

- **API Gateway**: REST API for exposing endpoints.
- **Lambda Functions**:
    - `UploadHandler`: Processes image upload to S3 and metadata to DynamoDB synchronously.
    - `DeleteHandler`: Deletes metadata from DynamoDB and image from S3 synchronously.
    - `ListHandler`: Queries DynamoDB for images with filters.
    - `DownloadHandler`: Generates pre-signed S3 URLs.
- **S3**: Stores image files.
- **DynamoDB**: Stores metadata (ImageId, UserId, Tags, S3Key, etc.).

## Data Schema

### DynamoDB Table: `ImagesMetadata`
- **PK**: `ImageId` (UUID)
- **GSI1 (UserIdIndex)**: 
    - PK: `UserId`
    - SK: `UploadDate`

## API Endpoints

1.  **POST /images** (Upload)
2.  **GET /images** (List)
3.  **GET /images/{imageId}/download** (Download)
4.  **DELETE /images/{imageId}** (Delete)

## Mermaid Diagram

```mermaid
graph TD
    User --> APIGW[API Gateway]
    
    subgraph Lambda Functions (Synchronous)
        APIGW --> Upload[Upload Handler]
        APIGW --> List[List Handler]
        APIGW --> Download[Download Handler]
        APIGW --> Delete[Delete Handler]
    end

    Upload --> S3[(S3 Bucket)]
    Upload --> DDB[(DynamoDB)]
    
    List --> DDB
    Download --> S3
    
    Delete --> DDB
    Delete --> S3
```
