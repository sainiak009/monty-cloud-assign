import boto3

LOCALSTACK_ENDPOINT = "http://localhost:4566"

def get_client(service):
    return boto3.client(
        service,
        endpoint_url=LOCALSTACK_ENDPOINT,
        region_name="us-east-1",
        aws_access_key_id="test",
        aws_secret_access_key="test"
    )

def setup_s3():
    s3 = get_client("s3")
    bucket_name = "instagram-images"
    try:
        s3.create_bucket(Bucket=bucket_name)
        print(f"Bucket {bucket_name} created.")
    except Exception as e:
        print(f"Error creating bucket: {e}")

def setup_dynamodb():
    ddb = get_client("dynamodb")
    table_name = "ImagesMetadata"
    try:
        ddb.create_table(
            TableName=table_name,
            KeySchema=[
                {'AttributeName': 'ImageId', 'KeyType': 'HASH'}
            ],
            AttributeDefinitions=[
                {'AttributeName': 'ImageId', 'AttributeType': 'S'},
                {'AttributeName': 'UserId', 'AttributeType': 'S'},
                {'AttributeName': 'UploadDate', 'AttributeType': 'S'}
            ],
            ProvisionedThroughput={'ReadCapacityUnits': 5, 'WriteCapacityUnits': 5},
            GlobalSecondaryIndexes=[
                {
                    'IndexName': 'UserIdIndex',
                    'KeySchema': [
                        {'AttributeName': 'UserId', 'KeyType': 'HASH'},
                        {'AttributeName': 'UploadDate', 'KeyType': 'RANGE'}
                    ],
                    'Projection': {'ProjectionType': 'ALL'},
                    'ProvisionedThroughput': {'ReadCapacityUnits': 5, 'WriteCapacityUnits': 5}
                }
            ]
        )
        print(f"Table {table_name} created.")
    except Exception as e:
        print(f"Error creating table: {e}")

if __name__ == "__main__":
    setup_s3()
    setup_dynamodb()
