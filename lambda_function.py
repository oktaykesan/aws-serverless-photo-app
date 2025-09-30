"""
AWS Lambda Function: PhotoUploadHandler

This Lambda function handles:
1. S3 Events - Automatically processes photo uploads and stores metadata
2. API Gateway - Provides REST API endpoints for photo management

Author: AWS Serverless Photo App
Version: 1.0
"""

import json
import boto3
import uuid
from datetime import datetime
from decimal import Decimal

# Initialize AWS service clients
dynamodb = boto3.resource('dynamodb')
s3 = boto3.client('s3')
sns = boto3.client('sns')

# DynamoDB table
table = dynamodb.Table('PhotoMetadata')

# SNS Topic ARN - REPLACE WITH YOUR OWN ARN
SNS_TOPIC_ARN = 'arn:aws:sns:REGION:ACCOUNT_ID:PhotoUploadNotifications'


def decimal_default(obj):
    """
    Helper function for JSON serialization of Decimal types from DynamoDB
    
    Args:
        obj: Object to serialize
        
    Returns:
        int: Integer representation of Decimal
        
    Raises:
        TypeError: If object is not Decimal
    """
    if isinstance(obj, Decimal):
        return int(obj)
    raise TypeError


def lambda_handler(event, context):
    """
    Main Lambda handler function
    
    Routes requests based on event type:
    - S3 events: Process photo uploads
    - API Gateway events: Handle REST API requests
    
    Args:
        event (dict): Lambda event object
        context (object): Lambda context object
        
    Returns:
        dict: Response object with statusCode and body
    """
    
    print(f"Event received: {json.dumps(event)}")
    
    # Check if request is from API Gateway
    if 'httpMethod' in event:
        return handle_api_request(event)
    
    # Check if event is from S3
    if 'Records' in event:
        return handle_s3_event(event)
    
    # Unknown event type
    return {
        'statusCode': 400,
        'body': json.dumps({'message': 'Unknown event type'})
    }


def handle_api_request(event):
    """
    Handle API Gateway requests
    
    Supports:
    - GET /photos: List all photos
    - POST /photos: Add photo metadata manually
    
    Args:
        event (dict): API Gateway event
        
    Returns:
        dict: HTTP response with headers and body
    """
    
    method = event['httpMethod']
    
    if method == 'GET':
        # List all photos
        try:
            response = table.scan()
            items = response.get('Items', [])
            
            return {
                'statusCode': 200,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                },
                'body': json.dumps({
                    'count': len(items),
                    'photos': items
                }, default=decimal_default)
            }
        except Exception as e:
            print(f"Error in GET handler: {str(e)}")
            return {
                'statusCode': 500,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                },
                'body': json.dumps({
                    'message': 'Error retrieving photos',
                    'error': str(e)
                })
            }
    
    elif method == 'POST':
        # Add photo metadata manually
        try:
            body = json.loads(event.get('body', '{}'))
            
            # Validate required fields
            if not body.get('fileName'):
                return {
                    'statusCode': 400,
                    'headers': {
                        'Content-Type': 'application/json',
                        'Access-Control-Allow-Origin': '*'
                    },
                    'body': json.dumps({
                        'message': 'fileName is required'
                    })
                }
            
            # Generate unique ID and timestamp
            photo_id = str(uuid.uuid4())
            upload_date = datetime.now().isoformat()
            
            # Create DynamoDB item
            item = {
                'PhotoId': photo_id,
                'fileName': body['fileName'],
                'uploadDate': upload_date,
                'fileSize': body.get('fileSize', 0),
                'bucketName': body.get('bucketName', 'manual-upload'),
                's3Key': body.get('s3Key', body['fileName']),
                'status': 'manual'
            }
            
            # Save to DynamoDB
            table.put_item(Item=item)
            
            return {
                'statusCode': 201,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                },
                'body': json.dumps({
                    'message': 'Photo metadata added successfully',
                    'photoId': photo_id,
                    'data': item
                }, default=decimal_default)
            }
            
        except Exception as e:
            print(f"Error in POST handler: {str(e)}")
            return {
                'statusCode': 500,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                },
                'body': json.dumps({
                    'message': 'Error adding photo metadata',
                    'error': str(e)
                })
            }
    
    # Method not supported
    return {
        'statusCode': 405,
        'headers': {
            'Content-Type': 'application/json',
            'Access-Control-Allow-Origin': '*'
        },
        'body': json.dumps({'message': 'Method not allowed'})
    }


def handle_s3_event(event):
    """
    Handle S3 upload events
    
    Processes photo uploads by:
    1. Extracting metadata from S3 event
    2. Storing metadata in DynamoDB
    3. Sending email notification via SNS
    
    Args:
        event (dict): S3 event object
        
    Returns:
        dict: Response object
    """
    
    try:
        for record in event['Records']:
            # Extract S3 event information
            bucket_name = record['s3']['bucket']['name']
            object_key = record['s3']['object']['key']
            file_size = record['s3']['object']['size']
            
            # Generate unique ID
            photo_id = str(uuid.uuid4())
            
            # Create timestamp
            upload_date = datetime.now().isoformat()
            
            # Save metadata to DynamoDB
            response = table.put_item(
                Item={
                    'PhotoId': photo_id,
                    'fileName': object_key,
                    'uploadDate': upload_date,
                    'fileSize': file_size,
                    'bucketName': bucket_name,
                    's3Key': object_key,
                    'status': 'uploaded'
                }
            )
            
            print(f"Metadata saved successfully: {photo_id}")
            
            # Send SNS notification
            try:
                sns_message = f"""
New Photo Uploaded! 📸

Photo ID: {photo_id}
File Name: {object_key}
Size: {file_size} bytes
Bucket: {bucket_name}
Upload Date: {upload_date}

Photo App Notification System
                """
                
                sns.publish(
                    TopicArn=SNS_TOPIC_ARN,
                    Subject='📸 New Photo Uploaded',
                    Message=sns_message
                )
                
                print(f"SNS notification sent for: {photo_id}")
            except Exception as sns_error:
                print(f"SNS error (continuing): {str(sns_error)}")
            
        return {
            'statusCode': 200,
            'body': json.dumps({
                'message': 'Photo processed successfully'
            })
        }
    
    except Exception as e:
        print(f"Error in S3 event handler: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps({
                'message': 'Error processing photo',
                'error': str(e)
            })
        }
