import json
import boto3
import sys
import time
def send_all_anime_characters(queue_url, profile_name='long-term-profile'):
    """Send all anime characters from anime_characters.json to SQS queue."""
    
    # Create SQS client with profile
    session = boto3.Session(profile_name=profile_name)
    sqs = session.client('sqs')
    
    # Load anime characters
    with open('anime_characters.json', 'r') as f:
        characters = json.load(f)
    
    print(f"📤 Sending {len(characters)} anime characters to queue...")
    print(f"Queue URL: {queue_url}\n")
    
    sent_count = 0
    failed_count = 0
    
    # Send each character as a separate message
    for i, character in enumerate(characters, 1):
        try:
            response = sqs.send_message(
                QueueUrl=queue_url,
                MessageBody=json.dumps(character),
                MessageAttributes={
                    'CharacterIndex': {
                        'StringValue': str(i),
                        'DataType': 'Number'
                    }
                }
            )
            sent_count += 1
            print(f"✅ [{i}/{len(characters)}] Sent: {character.get('name', 'Unknown')} - Message ID: {response['MessageId']}")
            time.sleep(2)
        except Exception as e:
            failed_count += 1
            print(f"❌ [{i}/{len(characters)}] Failed to send {character.get('name', 'Unknown')}: {str(e)}")
    
    print(f"\n📊 SUMMARY:")
    print(f"   Total characters: {len(characters)}")
    print(f"   Successfully sent: {sent_count}")
    print(f"   Failed: {failed_count}")
    
    return sent_count, failed_count

if __name__ == "__main__":
    # Get queue URL from command line or use default
    # if len(sys.argv) > 1:
    #     queue_url = sys.argv[1]
    # else:
    #     # You can get this from CloudFormation outputs
    #     print("Usage: python send_messages.py <QUEUE_URL>")
    #     print("\nTo get your queue URL, run:")
    #     print("aws cloudformation describe-stacks --stack-name anime-checker-stack --query 'Stacks[0].Outputs[?OutputKey==`QueueURL`].OutputValue' --output text --profile long-term-profile")
    #     sys.exit(1)
    queue_url = "https://sqs.eu-west-1.amazonaws.com/267269535187/anime-character-queue"
    send_all_anime_characters(queue_url)