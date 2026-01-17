import json
import pytest
import base64
import os
from unittest.mock import MagicMock, patch

# Set dummy AWS credentials for tests
os.environ["AWS_ACCESS_KEY_ID"] = "testing"
os.environ["AWS_SECRET_ACCESS_KEY"] = "testing"
os.environ["AWS_SECURITY_TOKEN"] = "testing"
os.environ["AWS_SESSION_TOKEN"] = "testing"
os.environ["AWS_DEFAULT_REGION"] = "us-east-1"
os.environ["IS_OFFLINE"] = "true"

from src.handlers.upload import handler as upload_handler
from src.handlers.list_images import handler as list_handler
from src.handlers.download import handler as download_handler
from src.handlers.delete import handler as delete_handler

@pytest.fixture
def mock_aws_clients():
    with patch("src.handlers.upload.s3") as mock_s3_up, \
         patch("src.handlers.upload.table") as mock_table_up, \
         patch("src.handlers.list_images.table") as mock_table_li, \
         patch("src.handlers.download.table") as mock_table_dl, \
         patch("src.handlers.download.s3") as mock_s3_dl, \
         patch("src.handlers.delete.table") as mock_table_de, \
         patch("src.handlers.delete.s3") as mock_s3_de:
        
        yield {
            "s3_up": mock_s3_up,
            "table_up": mock_table_up,
            "table_li": mock_table_li,
            "table_dl": mock_table_dl,
            "s3_dl": mock_s3_dl,
            "table_de": mock_table_de,
            "s3_de": mock_s3_de
        }

def test_upload_handler(mock_aws_clients):
    image_content = b"fake image content"
    event = {
        "body": json.dumps({
            "userId": "user1",
            "fileName": "test.jpg",
            "image": base64.b64encode(image_content).decode("utf-8"),
            "tags": ["test"]
        })
    }
    
    response = upload_handler(event, None)
    
    assert response["statusCode"] == 201
    assert "imageId" in json.loads(response["body"])
    mock_aws_clients["s3_up"].put_object.assert_called_once()
    mock_aws_clients["table_up"].put_item.assert_called_once()

def test_list_handler(mock_aws_clients):
    mock_aws_clients["table_li"].query.return_value = {"Items": [{"ImageId": "1", "UserId": "user1"}]}
    
    event = {
        "queryStringParameters": {"userId": "user1"}
    }
    
    response = list_handler(event, None)
    
    assert response["statusCode"] == 200
    items = json.loads(response["body"])
    assert len(items) == 1
    assert items[0]["ImageId"] == "1"

def test_download_handler(mock_aws_clients):
    mock_aws_clients["table_dl"].get_item.return_value = {"Item": {"S3Key": "some/key"}}
    mock_aws_clients["s3_dl"].generate_presigned_url.return_value = "http://presigned-url"
    
    event = {
        "pathParameters": {"imageId": "123"}
    }
    
    response = download_handler(event, None)
    
    assert response["statusCode"] == 200
    assert json.loads(response["body"])["downloadUrl"] == "http://presigned-url"

def test_delete_handler(mock_aws_clients):
    mock_aws_clients["table_de"].get_item.return_value = {"Item": {"S3Key": "some/key"}}
    
    event = {
        "pathParameters": {"imageId": "123"}
    }
    
    response = delete_handler(event, None)
    
    assert response["statusCode"] == 200
    mock_aws_clients["table_de"].delete_item.assert_called_once()
    mock_aws_clients["s3_de"].delete_object.assert_called_once()
