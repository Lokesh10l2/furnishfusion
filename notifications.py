import os
import boto3
from botocore.exceptions import BotoCoreError, ClientError

def publish_order(order):
    # Publish to SNS; subscribe the Lambda in aws/lambda_function.py to this topic.
    if os.getenv("USE_AWS", "false").lower() != "true":
        return {"sent": False, "mode": "local"}
    topic = os.getenv("SNS_TOPIC_ARN", "").strip()
    if not topic:
        return {"sent": False, "mode": "aws", "reason": "SNS_TOPIC_ARN is not configured"}
    try:
        sns = boto3.client("sns", region_name=os.getenv("AWS_REGION", "ap-south-1"))
        message = "\n".join(f"{k}={v}" for k, v in order.items())
        sns.publish(TopicArn=topic, Subject=f"FurnishFusion order {order['order_code']}", Message=message)
        return {"sent": True, "mode": "sns"}
    except (BotoCoreError, ClientError) as exc:
        return {"sent": False, "mode": "aws", "reason": str(exc)}
