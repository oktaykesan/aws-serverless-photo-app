# Setup Guide - AWS Serverless Photo Application

This guide will walk you through deploying the serverless photo application on AWS.

## Prerequisites

- AWS Account (Free Tier eligible)
- AWS CLI installed (optional but recommended)
- Basic knowledge of AWS Console
- Email address for SNS notifications

## Estimated Setup Time

30-45 minutes

---

## Step 1: Create S3 Buckets

### 1.1 Create Originals Bucket

1. Go to **AWS Console** → **S3**
2. Click **"Create bucket"**
3. Configure:
   - **Bucket name**: `photo-app-originals-[your-unique-id]`
   - **AWS Region**: Choose your preferred region (e.g., `eu-north-1`)
   - **Block all public access**: ✅ Keep enabled
   - **Bucket Versioning**: Disabled
   - **Default encryption**: Enable (SSE-S3)
4. Click **"Create bucket"**

### 1.2 Create Thumbnails Bucket

Repeat the same process with:
- **Bucket name**: `photo-app-thumbnails-[your-unique-id]`

---

## Step 2: Create DynamoDB Table

1. Go to **AWS Console** → **DynamoDB**
2. Click **"Create table"**
3. Configure:
   - **Table name**: `PhotoMetadata`
   - **Partition key**: `PhotoId` (String)
   - **Table settings**: Customize settings
   - **Read/write capacity**: On-demand
   - **Encryption**: Owned by Amazon DynamoDB
4. Click **"Create table"**
5. Wait for table status to become **Active**

---

## Step 3: Create Lambda Function

### 3.1 Create Function

1. Go to **AWS Console** → **Lambda**
2. Click **"Create function"**
3. Configure:
   - **Function option**: Author from scratch
   - **Function name**: `PhotoUploadHandler`
   - **Runtime**: Python 3.12
   - **Architecture**: x86_64
   - **Permissions**: Create a new role with basic Lambda permissions
4. Click **"Create function"**

### 3.2 Add IAM Permissions

1. In Lambda function page, go to **Configuration** → **Permissions**
2. Click on the **Role name** (opens IAM console)
3. Click **"Add permissions"** → **"Attach policies"**
4. Add these policies:
   - `AmazonS3FullAccess`
   - `AmazonDynamoDBFullAccess`
   - `AmazonSNSFullAccess`
5. Click **"Add permissions"**

### 3.3 Deploy Lambda Code

1. Return to Lambda console → **Code** tab
2. Copy the code from `lambda_function.py` in this repository
3. **Important**: Update line 19 with your SNS Topic ARN (we'll get this in Step 4)
4. Click **"Deploy"**

### 3.4 Configure S3 Trigger

1. Click **"Add trigger"**
2. Configure:
   - **Source**: S3
   - **Bucket**: Select `photo-app-originals-[your-id]`
   - **Event type**: All object create events
   - **Suffix**: `.jpg`
   - **Acknowledge recursive invocation**: ✅ Check
3. Click **"Add"**

---

## Step 4: Create SNS Topic and Subscription

### 4.1 Create SNS Topic

1. Go to **AWS Console** → **SNS**
2. Click **"Topics"** → **"Create topic"**
3. Configure:
   - **Type**: Standard
   - **Name**: `PhotoUploadNotifications`
   - **Display name**: `Photo Alerts`
4. Click **"Create topic"**
5. **Copy the Topic ARN** (e.g., `arn:aws:sns:region:account-id:PhotoUploadNotifications`)

### 4.2 Update Lambda with SNS ARN

1. Go back to Lambda → `PhotoUploadHandler` → **Code**
2. Update line 19: Replace with your actual SNS Topic ARN
3. Click **"Deploy"**

### 4.3 Create Email Subscription

1. In SNS topic page, go to **"Subscriptions"** tab
2. Click **"Create subscription"**
3. Configure:
   - **Protocol**: Email
   - **Endpoint**: Your email address
4. Click **"Create subscription"**
5. **Check your email** and click "Confirm subscription" link
6. Status should change to **"Confirmed"**

---

## Step 5: Create API Gateway

### 5.1 Create REST API

1. Go to **AWS Console** → **API Gateway**
2. Click **"Create API"**
3. Choose **REST API** (not HTTP API) → Click **"Build"**
4. Configure:
   - **Protocol**: REST
   - **Create new API**: New API
   - **API name**: `PhotoAppAPI`
   - **Endpoint Type**: Regional
5. Click **"Create API"**

### 5.2 Create Resource

1. Click **"Actions"** → **"Create Resource"** (or "Create resource" button)
2. Configure:
   - **Resource Name**: `photos`
   - **Enable API Gateway CORS**: ✅ Check
3. Click **"Create Resource"**

### 5.3 Create GET Method

1. Select `/photos` resource
2. Click **"Create method"**
3. Configure:
   - **Method type**: GET
   - **Integration type**: Lambda function
   - **Lambda proxy integration**: ✅ Enable
   - **Lambda function**: Select `PhotoUploadHandler`
4. Click **"Create method"**
5. Confirm permission prompt

### 5.4 Create POST Method

1. Select `/photos` resource again
2. Click **"Create method"**
3. Configure:
   - **Method type**: POST
   - **Integration type**: Lambda function
   - **Lambda proxy integration**: ✅ Enable
   - **Lambda function**: Select `PhotoUploadHandler`
4. Click **"Create method"**

### 5.5 Deploy API

1. Click **"Deploy API"** button
2. Configure:
   - **Deployment stage**: [New Stage]
   - **Stage name**: `prod`
3. Click **"Deploy"**
4. **Copy the Invoke URL** (e.g., `https://xxxxx.execute-api.region.amazonaws.com/prod`)

---

## Step 6: Create CloudWatch Dashboard

### 6.1 Create Dashboard

1. Go to **AWS Console** → **CloudWatch**
2. Click **"Dashboards"** → **"Create dashboard"**
3. **Dashboard name**: `PhotoAppDashboard`
4. Click **"Create dashboard"**

### 6.2 Add Lambda Metrics Widget

1. Click **"Add widget"**
2. Select **Line** → Click **"Next"**
3. Search for **Lambda** metrics
4. Select **By Function Name**
5. Choose `PhotoUploadHandler` and select:
   - Invocations
   - Errors
   - Duration
6. Click **"Create widget"**

### 6.3 Add DynamoDB Widget

1. Click **"Add widget"**
2. Select **Number** → Click **"Next"**
3. Search for **DynamoDB** → **Table Metrics**
4. Select `PhotoMetadata` → **ConsumedReadCapacityUnits**
5. Click **"Create widget"**

### 6.4 Add API Gateway Widget

1. Click **"Add widget"**
2. Select **Line** → Click **"Next"**
3. Search for **API Gateway** → **By API Name**
4. Select `PhotoAppAPI` and choose:
   - Count
   - 4XXError
   - 5XXError
5. Click **"Create widget"**

### 6.5 Save Dashboard

Click **"Save dashboard"**

---

## Step 7: Test the Application

### Test 1: Upload Photo via S3

1. Go to **S3** → `photo-app-originals-[your-id]`
2. Click **"Upload"**
3. Upload a `.jpg` file
4. **Expected results**:
   - DynamoDB record created
   - Email notification received
   - CloudWatch logs show success

### Test 2: Test GET API

Open browser or use curl:

```bash
curl https://your-api-url.execute-api.region.amazonaws.com/prod/photos
```

**Expected response**: JSON with photo list

### Test 3: Test POST API

Using curl:

```bash
curl -X POST https://your-api-url.amazonaws.com/prod/photos \
  -H "Content-Type: application/json" \
  -d '{"fileName": "test.jpg", "fileSize": 50000}'
```

**Expected response**: 201 Created with photo metadata

---

## Troubleshooting

### Lambda Not Triggering

- Check S3 trigger configuration
- Verify IAM role has S3 permissions
- Check CloudWatch logs for errors

### Email Not Received

- Verify SNS subscription is "Confirmed"
- Check spam folder
- Verify SNS Topic ARN in Lambda code

### API Gateway 403 Error

- Redeploy API to `prod` stage
- Check Lambda permissions for API Gateway

### DynamoDB Access Denied

- Verify IAM role has DynamoDB permissions
- Check table name matches in code

---

## Cost Monitoring

Monitor your AWS costs:

1. Go to **AWS Billing Dashboard**
2. Enable **Cost Explorer**
3. Set up **Budget Alerts** (recommended: $5/month alert)

---

## Clean Up (Optional)

To avoid charges after Free Tier:

1. Delete S3 buckets (empty them first)
2. Delete DynamoDB table
3. Delete Lambda function
4. Delete API Gateway
5. Delete SNS topic
6. Delete CloudWatch dashboard
7. Delete IAM roles

---

## Next Steps

- Implement image thumbnail generation
- Add authentication with Cognito
- Set up CI/CD pipeline
- Add CloudFront CDN
- Implement search functionality

---

## Support

If you encounter issues:
1. Check CloudWatch logs
2. Review IAM permissions
3. Verify all resources are in the same region
4. Check AWS service quotas

---

**Congratulations! Your serverless photo application is now live! 🎉**
