import json
import os
from src.utils.aws_clients import get_boto3_resource
from boto3.dynamodb.conditions import Key, Attr

TABLE_NAME = os.environ.get("DYNAMODB_TABLE", "ImagesMetadata")
dynamodb = get_boto3_resource("dynamodb")
table = dynamodb.Table(TABLE_NAME)

def handler(event, context):
    try:
        query_params = event.get("queryStringParameters", {}) or {}
        user_id = query_params.get("userId")
        tag = query_params.get("tag")

        results = []
        
        if user_id:
            response = table.query(
                IndexName="UserIdIndex",
                KeyConditionExpression=Key("UserId").eq(user_id)
            )
            results = response.get("Items", [])
            if tag:
                results = [item for item in results if tag in item.get("Tags", [])]
        elif tag:
            response = table.scan(
                FilterExpression=Attr("Tags").contains(tag)
            )
            results = response.get("Items", [])
        else:
            response = table.scan()
            results = response.get("Items", [])

        return {
            "statusCode": 200,
            "body": json.dumps(results)
        }

    except Exception as e:
        print(f"Error in list handler: {e}")
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)})
        }
