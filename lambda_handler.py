import json
import logging
import time

# Set up logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

def is_anime_character_structure(message_content):
    """Check if the message matches the AnimeCharacter model structure."""
    try:
        # Try to parse as JSON if it's a string
        if isinstance(message_content, str):
            try:
                data = json.loads(message_content)
            except json.JSONDecodeError:
                return False, None
        elif isinstance(message_content, dict):
            data = message_content
        else:
            return False, None
        
        # Check if it has the required anime character fields
        required_fields = ['name', 'age', 'anime_title', 'role']
        if all(field in data for field in required_fields):
            return True, data
        else:
            return False, None
            
    except Exception as e:
        logger.error(f"Error checking anime character structure: {str(e)}")
        return False, None

def get_retry_count(record):
    """Extract retry count from SQS message attributes."""
    # Check message attributes first
    if 'messageAttributes' in record and record['messageAttributes']:
        retry_attr = record['messageAttributes'].get('ApproximateReceiveCount')
        if retry_attr and 'stringValue' in retry_attr:
            return int(retry_attr['stringValue']) - 1  # Convert to retry count (0-based)
    
    # Check record attributes
    if 'attributes' in record and record['attributes']:
        receive_count = record['attributes'].get('ApproximateReceiveCount', '1')
        return int(receive_count) - 1  # Convert to retry count (0-based)
    
    return 0  # Default to 0 retries

def lambda_handler(event, context):
    """Lambda handler function."""
    logger.info(f"Received event: {json.dumps(event)}")
    
    processed_messages = 0
    anime_characters_found = 0
    
    # Process each SQS record
    for record in event.get('Records', []):
        try:
            # Get message body
            message_body = record.get('body', '')
            logger.info(f"Processing message: {message_body}")
            
            # Parse JSON if it's a JSON string
            try:
                if message_body.startswith('{') or message_body.startswith('['):
                    parsed_body = json.loads(message_body)
                    # If it's a nested message (like from SNS), extract the actual message
                    if isinstance(parsed_body, dict) and 'Message' in parsed_body:
                        try:
                            message_content = json.loads(parsed_body['Message'])
                        except json.JSONDecodeError:
                            message_content = parsed_body['Message']
                    else:
                        message_content = parsed_body
                else:
                    message_content = message_body
            except json.JSONDecodeError:
                message_content = message_body
            
            # Get retry count
            retry_count = get_retry_count(record)
            
            # Check if message matches anime character structure
            is_anime, anime_data = is_anime_character_structure(message_content)
            
            if is_anime:
                anime_characters_found += 1
                print(f"🎌 ANIME CHARACTER DETECTED!")
                print(f"   Name: {anime_data.get('name', 'Unknown')}")
                print(f"   Age: {anime_data.get('age', 'Unknown')}")
                print(f"   Anime Title: {anime_data.get('anime_title', 'Unknown')}")
                print(f"   Role: {anime_data.get('role', 'Unknown')}")
                print(f"   Retry Count: {retry_count}")
                print(f"   Message ID: {record.get('messageId', 'N/A')}")
                
                logger.info(f"Anime character found: {anime_data.get('name')} (retry: {retry_count})")
            else:
                print(f"❌ Message does not match anime character structure")
                print(f"   Retry Count: {retry_count}")
                print(f"   Message: {str(message_content)[:100]}{'...' if len(str(message_content)) > 100 else ''}")
                
                logger.info(f"No anime character structure found in message (retry: {retry_count})")
            
            processed_messages += 1
            
        except Exception as e:
            logger.error(f"Error processing record: {str(e)}")
            print(f"❌ Error processing message: {str(e)}")
    
    # Summary
    print(f"\n📊 PROCESSING SUMMARY:")
    print(f"   Total messages processed: {processed_messages}")
    print(f"   Anime characters found: {anime_characters_found}")
    #sleep for 40 seconds to allow for visibility timeout testing
    time.sleep(40)
    return {
        'statusCode': 200,
        'body': json.dumps({
            'processed': processed_messages,
            'anime_found': anime_characters_found,
            'message': 'Successfully processed SQS messages'
        })
    }

# For local testing
if __name__ == "__main__":
    # Test event structure
    test_event = {
        "Records": [
            {
                "messageId": "test-123",
                "body": '{"name": "Naruto", "age": 17, "anime_title": "Naruto", "role": "protagonist"}',
                "attributes": {
                    "ApproximateReceiveCount": "1"
                }
            },
            {
                "messageId": "test-456", 
                "body": '{"title": "Not anime", "content": "Random message"}',
                "attributes": {
                    "ApproximateReceiveCount": "2"
                }
            }
        ]
    }
    
    # Test the handler
    result = lambda_handler(test_event, None)
    print(f"\nFunction result: {result}")

