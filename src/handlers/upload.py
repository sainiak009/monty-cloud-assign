import json
import uuid
import base64
import os
from datetime import datetime
from src.utils.aws_clients import get_boto3_client, get_boto3_resource

S3_BUCKET = os.environ.get("S3_BUCKET", "instagram-images")
TABLE_NAME = os.environ.get("DYNAMODB_TABLE", "ImagesMetadata")

s3 = get_boto3_client("s3")
dynamodb = get_boto3_resource("dynamodb")
table = dynamodb.Table(TABLE_NAME)

def handler(event, context):
    try:
        body = json.loads(event.get("body", "{}"))
        user_id = body.get("userId")
        file_name = body.get("fileName")
        image_data_base64 = body.get("image")
        tags = body.get("tags", [])

        if not user_id or not file_name or not image_data_base64:
            return {
                "statusCode": 400,
                "body": json.dumps({"error": "Missing required fields: userId, fileName, image"})
            }

        image_id = str(uuid.uuid4())
        s3_key = f"uploads/{user_id}/{image_id}/{file_name}"
        image_bytes = base64.b64decode(image_data_base64)
        upload_date = datetime.utcnow().isoformat()

        # Synchronous S3 upload
        s3.put_object(
            Bucket=S3_BUCKET,
            Key=s3_key,
            Body=image_bytes,
            ContentType=body.get("contentType", "image/jpeg")
        )
        
        # Synchronous DynamoDB insertion
        table.put_item(Item={
            "ImageId": image_id,
            "UserId": user_id,
            "FileName": file_name,
            "S3Key": s3_key,
            "Tags": tags,
            "UploadDate": upload_date,
            "Size": len(image_bytes)
        })

        return {
            "statusCode": 201,
            "body": json.dumps({
                "message": "Upload successful",
                "imageId": image_id
            })
        }

    except Exception as e:
        print(f"Error in upload handler: {e}")
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)})
        }
