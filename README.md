# Anime Character SQS Lambda Checker

This project deploys a Lambda function that processes SQS messages to detect anime character data and displays retry counts. The Lambda function checks if incoming messages match the anime character structure defined in `generate_json.py`.

## Project Structure

```
TestSnsLambda/
├── anime-lambda-sqs.yaml      # CloudFormation template
├── generate_json.py           # Anime character model and JSON generator
├── anime_characters.json      # Generated anime character data
└── README.md                  # This file
```

## Anime Character Model

The system detects messages with this structure:
```json
{
    "name": "Character_1",
    "age": 10,
    "anime_title": "Anime_1",
    "role": "protagonist"
}
```

## Architecture

- **SQS Queue**: `anime-character-queue` - Receives messages
- **Lambda Function**: `anime-character-checker` - Processes messages
- **Dead Letter Queue**: `anime-character-dlq` - Failed messages after 3 retries
- **Event Source Mapping**: Automatically triggers Lambda from SQS

## Prerequisites

1. **AWS CLI** installed and configured
2. **AWS Profile** with appropriate permissions:
   - CloudFormation permissions
   - Lambda permissions
   - SQS permissions
   - IAM role creation permissions

## Deployment Steps

### 1. Clone/Navigate to Project
```bash
cd /private/var/lib/TestSnsLambda
```

### 2. Create S3 Bucket for Lambda Code
```bash
# Create a unique bucket name (replace 'your-unique-name' with something unique)
BUCKET_NAME="anime-lambda-code-$(date +%s)"

# Create the S3 bucket
aws s3 mb s3://$BUCKET_NAME --profile long-term-profile

# Store bucket name for later use
echo $BUCKET_NAME > bucket-name.txt
```

### 3. Create Lambda Deployment Package
```bash
# Create zip file with Lambda code
zip lambda_function.zip lambda_handler.py

# Upload to S3
aws s3 cp lambda_function.zip s3://$BUCKET_NAME/lambda_function.zip --profile long-term-profile
```

### 4. Update CloudFormation Template
Add the S3 bucket parameter to your `anime-lambda-sqs.yaml`:

```yaml
Parameters:
  LambdaCodeBucket:
    Type: String
    Description: S3 bucket containing Lambda deployment package
    Default: your-bucket-name-here
```

### 5. Validate Template
```bash
# Optional: Validate CloudFormation template
aws cloudformation validate-template \
  --template-body file://anime-lambda-sqs.yaml \
  --profile long-term-profile
```

### 6. Deploy Stack
```bash
# Deploy with bucket parameter
aws cloudformation create-stack \
  --stack-name anime-checker-stack \
  --template-body file://anime-lambda-sqs.yaml \
  --capabilities CAPABILITY_NAMED_IAM \
  --parameters ParameterKey=LambdaCodeBucket,ParameterValue=$BUCKET_NAME \
  --profile long-term-profile
```

### 7. Monitor Deployment
```bash
# Check stack status
aws cloudformation describe-stacks \
  --stack-name anime-checker-stack \
  --profile long-term-profile \
  --query 'Stacks[0].StackStatus'

# Watch stack events
aws cloudformation describe-stack-events \
  --stack-name anime-checker-stack \
  --profile long-term-profile \
  --query 'StackEvents[0:10].[Timestamp,ResourceStatus,ResourceStatusReason]' \
  --output table
```

### 8. Get Stack Outputs
```bash
aws cloudformation describe-stacks \
  --stack-name anime-checker-stack \
  --profile long-term-profile \
  --query 'Stacks[0].Outputs'
```

## Updating Lambda Code

When you make changes to `lambda_handler.py`:

```bash
# Re-create zip file
zip lambda_function.zip lambda_handler.py

# Upload to S3
BUCKET_NAME=$(cat bucket-name.txt)
aws s3 cp lambda_function.zip s3://$BUCKET_NAME/lambda_function.zip --profile long-term-profile

# Update Lambda function
aws lambda update-function-code \
  --function-name anime-character-checker \
  --s3-bucket $BUCKET_NAME \
  --s3-key lambda_function.zip \
  --profile long-term-profile
```

## Quick Deployment Script

For a complete automated deployment, you can run this one-liner:

```bash
# Complete deployment in one command
BUCKET_NAME="anime-lambda-code-$(date +%s)" && \
aws s3 mb s3://$BUCKET_NAME --profile long-term-profile && \
zip lambda_function.zip lambda_handler.py && \
aws s3 cp lambda_function.zip s3://$BUCKET_NAME/lambda_function.zip --profile long-term-profile && \
aws cloudformation create-stack \
  --stack-name anime-checker-stack \
  --template-body file://anime-lambda-sqs.yaml \
  --capabilities CAPABILITY_NAMED_IAM \
  --parameters ParameterKey=LambdaCodeBucket,ParameterValue=$BUCKET_NAME \
  --profile long-term-profile && \
echo $BUCKET_NAME > bucket-name.txt && \
echo "Deployment started! Bucket: $BUCKET_NAME"
```

## Testing the System

### 1. Send Test Message to Queue
```bash
# Get queue URL from stack outputs
QUEUE_URL=$(aws cloudformation describe-stacks \
  --stack-name anime-checker-stack \
  --profile long-term-profile \
  --query 'Stacks[0].Outputs[?OutputKey==`QueueURL`].OutputValue' \
  --output text)

# Send anime character message
aws sqs send-message \
  --queue-url $QUEUE_URL \
  --message-body '{"name":"Naruto","age":17,"anime_title":"Naruto Shippuden","role":"protagonist"}' \
  --profile long-term-profile

# Send non-anime message (for comparison)
aws sqs send-message \
  --queue-url $QUEUE_URL \
  --message-body '{"title":"Random message","content":"This is not an anime character"}' \
  --profile long-term-profile
```

### 2. View Lambda Logs
```bash
# Tail logs in real-time
aws logs tail "/aws/lambda/anime-character-checker" \
  --follow \
  --profile long-term-profile

# Get recent logs
aws logs describe-log-streams \
  --log-group-name "/aws/lambda/anime-character-checker" \
  --profile long-term-profile
```

## Expected Output

### ✅ Valid Anime Character Message:
```
🎌 ANIME CHARACTER DETECTED!
   Name: Naruto
   Age: 17
   Anime Title: Naruto Shippuden
   Role: protagonist
   Retry Count: 0
   Message ID: abc123-def456
```

### ❌ Invalid Message:
```
❌ Message does not match anime character structure
   Retry Count: 0
   Message: {"title":"Random message","content":"This is not an anime character"}
```

## Stack Management

### Update Stack
```bash
aws cloudformation update-stack \
  --stack-name anime-checker-stack \
  --template-body file://anime-lambda-sqs.yaml \
  --capabilities CAPABILITY_NAMED_IAM \
  --profile long-term-profile
```

### Delete Stack
```bash
aws cloudformation delete-stack \
  --stack-name anime-checker-stack \
  --profile long-term-profile
```

## Troubleshooting

### Common Issues

1. **"Model validation failed" Error**
   - Check CloudFormation template syntax
   - Ensure all property names are correct

2. **Stack in ROLLBACK_COMPLETE State**
   ```bash
   aws cloudformation delete-stack --stack-name anime-checker-stack --profile long-term-profile
   # Wait for deletion, then redeploy
   ```

3. **Lambda Not Triggered**
   - Check if messages are in the queue
   - Verify Event Source Mapping is enabled
   - Check Lambda function logs

4. **Permission Errors**
   - Ensure AWS profile has necessary permissions
   - Check IAM role policies in the template

### Debugging Commands

```bash
# Check queue attributes
aws sqs get-queue-attributes \
  --queue-url $QUEUE_URL \
  --attribute-names All \
  --profile long-term-profile

# List Lambda functions
aws lambda list-functions \
  --profile long-term-profile \
  --query 'Functions[?FunctionName==`anime-character-checker`]'

# Check Event Source Mappings
aws lambda list-event-source-mappings \
  --function-name anime-character-checker \
  --profile long-term-profile
```

## Configuration

### Retry Behavior
- Messages are retried up to **3 times**
- Failed messages go to **Dead Letter Queue**
- Visibility timeout: **300 seconds** (5 minutes)

### Batch Processing
- Processes up to **10 messages** at once
- Maximum batching window: **5 seconds**

## Resources Created

| Resource Type | Name | Description |
|---------------|------|-------------|
| SQS Queue | `anime-character-queue` | Main message queue |
| SQS Queue | `anime-character-dlq` | Dead letter queue |
| Lambda Function | `anime-character-checker` | Message processor |
| IAM Role | `anime-lambda-execution-role` | Lambda execution permissions |
| Event Source Mapping | `LambdaSQSEventSourceMapping` | SQS → Lambda trigger |

## Cost Considerations

- **Lambda**: Pay per invocation and execution time
- **SQS**: Pay per message (first 1M requests/month free)
- **CloudWatch Logs**: Pay for log storage and data ingestion

## Security

- Lambda function has minimal required permissions
- Only accesses specified SQS queues
- Uses AWS managed policies where possible
- All resources are properly tagged and named