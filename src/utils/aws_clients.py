import boto3
import os

LOCALSTACK_ENDPOINT = os.environ.get("LOCALSTACK_ENDPOINT", "http://localhost:4566")
IS_OFFLINE = os.environ.get("IS_OFFLINE", "false") == "true"

def get_boto3_client(service):
    if IS_OFFLINE:
        return boto3.client(
            service,
            endpoint_url=LOCALSTACK_ENDPOINT,
            region_name="us-east-1",
            aws_access_key_id="test",
            aws_secret_access_key="test"
        )
    return boto3.client(service)

def get_boto3_resource(service):
    if IS_OFFLINE:
        return boto3.resource(
            service,
            endpoint_url=LOCALSTACK_ENDPOINT,
            region_name="us-east-1",
            aws_access_key_id="test",
            aws_secret_access_key="test"
        )
    return boto3.resource(service)
