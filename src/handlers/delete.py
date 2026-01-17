import json
import os
from src.utils.aws_clients import get_boto3_client, get_boto3_resource

S3_BUCKET = os.environ.get("S3_BUCKET", "instagram-images")
TABLE_NAME = os.environ.get("DYNAMODB_TABLE", "ImagesMetadata")

s3 = get_boto3_client("s3")
dynamodb = get_boto3_resource("dynamodb")
table = dynamodb.Table(TABLE_NAME)

def handler(event, context):
    try:
        image_id = event.get("pathParameters", {}).get("imageId")
        if not image_id:
            return {"statusCode": 400, "body": json.dumps({"error": "Missing imageId"})}

        response = table.get_item(Key={"ImageId": image_id})
        item = response.get("Item")
        
        if not item:
            return {"statusCode": 404, "body": json.dumps({"error": "Image not found"})}

        s3_key = item["S3Key"]
        
        # Synchronous deletion
        table.delete_item(Key={"ImageId": image_id})
        s3.delete_object(Bucket=S3_BUCKET, Key=s3_key)
        
        return {
            "statusCode": 200,
            "body": json.dumps({"message": "Deletion successful", "imageId": image_id})
        }

    except Exception as e:
        print(f"Error in delete handler: {e}")
        return {"statusCode": 500, "body": json.dumps({"error": str(e)})}
