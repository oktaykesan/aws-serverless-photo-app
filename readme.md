# 📸 AWS Serverless Photo Application

A fully serverless photo management application built with AWS services. This project demonstrates event-driven architecture, REST API development, and cloud-native design patterns using AWS Free Tier.

## 🏗️ Architecture

This project uses a completely serverless architecture:

- **Amazon S3** - Photo storage (originals & thumbnails buckets)
- **AWS Lambda** - Serverless compute for business logic
- **Amazon DynamoDB** - NoSQL database for metadata
- **API Gateway** - RESTful API endpoints
- **Amazon SNS** - Email notifications
- **CloudWatch** - Monitoring, logging, and dashboards
- **IAM** - Security and access management

## ✨ Features

- ✅ Automatic photo metadata extraction and storage
- ✅ RESTful API for CRUD operations
- ✅ Real-time email notifications on photo uploads
- ✅ CloudWatch monitoring dashboard
- ✅ Event-driven architecture
- ✅ 100% serverless (no server management required)
- ✅ Cost-effective (runs on AWS Free Tier)

## 🚀 How It Works

### Photo Upload Flow:

1. User uploads a photo to S3 bucket
2. S3 event automatically triggers Lambda function
3. Lambda function:
   - Extracts metadata and generates unique ID
   - Stores metadata in DynamoDB
   - Sends email notification via SNS
4. CloudWatch logs all operations

### API Usage:

```bash
# List all photos
GET https://your-api-url.execute-api.region.amazonaws.com/prod/photos

# Add photo metadata manually
POST https://your-api-url.execute-api.region.amazonaws.com/prod/photos
Content-Type: application/json

{
  "fileName": "vacation-photo.jpg",
  "fileSize": 2048000
}
```

**Response Example:**
```json
{
  "count": 2,
  "photos": [
    {
      "PhotoId": "550e8400-e29b-41d4-a716-446655440000",
      "fileName": "vacation-photo.jpg",
      "uploadDate": "2025-09-30T10:30:00.123456",
      "fileSize": 2048000,
      "bucketName": "photo-app-originals-bucket",
      "status": "uploaded"
    }
  ]
}
```

## 📊 Monitoring

CloudWatch Dashboard provides real-time metrics:
- Lambda invocation count and duration
- API Gateway request statistics
- DynamoDB read/write capacity usage
- Error rates and logs

## 💰 Cost

This project runs entirely on **AWS Free Tier**:
- **Lambda**: First 1M requests/month free
- **DynamoDB**: 25GB storage + 25 RCU/WCU free
- **S3**: 5GB storage free
- **API Gateway**: First 1M requests/month free
- **SNS**: First 1,000 email notifications free

Estimated cost after Free Tier: ~$0.50-$2/month for light usage.

## 🛠️ Tech Stack

- **Python 3.12** - Lambda runtime
- **boto3** - AWS SDK for Python
- **AWS Lambda** - Serverless compute
- **Amazon DynamoDB** - NoSQL database
- **Amazon S3** - Object storage
- **API Gateway** - REST API
- **Amazon SNS** - Pub/Sub messaging
- **CloudWatch** - Monitoring & logging

## 📝 Setup Guide

See [setup_guide.md](setup_guide.md) for detailed deployment instructions.

**Quick Start:**
1. Create S3 buckets (originals & thumbnails)
2. Create DynamoDB table
3. Deploy Lambda function
4. Configure API Gateway
5. Set up SNS topic and email subscription
6. Create CloudWatch dashboard

## 🔐 Security Best Practices

- IAM roles follow least privilege principle
- S3 buckets are private by default
- API Gateway has CORS protection
- All services use encryption at rest (SSE-S3)
- CloudWatch logs for audit trail
- No hardcoded credentials

## 📈 Future Enhancements

- [ ] Image thumbnail generation using PIL/Pillow
- [ ] S3 presigned URLs for secure uploads
- [ ] API authentication with Cognito
- [ ] CloudFront CDN integration
- [ ] Image search with Elasticsearch
- [ ] Step Functions for complex workflows
- [ ] CI/CD pipeline with GitHub Actions
- [ ] Infrastructure as Code (CloudFormation/Terraform)

## 🧪 Testing

Test the API using curl:

```bash
# Test GET endpoint
curl https://your-api-url.amazonaws.com/prod/photos

# Test POST endpoint
curl -X POST https://your-api-url.amazonaws.com/prod/photos \
  -H "Content-Type: application/json" \
  -d '{"fileName": "test.jpg", "fileSize": 50000}'
```

## 📚 Learning Resources

This project demonstrates:
- Event-driven architecture patterns
- Serverless computing concepts
- AWS service integration
- REST API design
- NoSQL database operations
- Cloud monitoring and observability

## 🤝 Contributing

This is an educational project. Feel free to fork and experiment!

## 👤 Author

Oktay Kesan/Junior Cloud Engineer

## 📄 License

MIT License - Free for educational use.

---

⭐ **If you found this project helpful, please consider giving it a star!**

## 🔗 Related Projects

- AWS Lambda Best Practices
- Serverless Architecture Patterns
- Event-Driven Design

---

**Tech Stack:** AWS Lambda • Python • DynamoDB • S3 • API Gateway • SNS • CloudWatch • Serverless • Event-Driven Architecture
