# SNS-triggered Lambda: deliver order confirmation email with Amazon SES.
import json, os, boto3
ses = boto3.client("ses", region_name=os.getenv("AWS_REGION", "ap-south-1"))
SENDER = os.environ["SES_SENDER_EMAIL"]

def lambda_handler(event, context):
    results = []
    for record in event.get("Records", []):
        message = record.get("Sns", {}).get("Message", "")
        fields = {}
        for line in message.splitlines():
            if "=" in line:
                key, value = line.split("=", 1)
                fields[key.strip()] = value.strip()
        recipient = fields.get("customer_email")
        if not recipient:
            results.append({"status":"skipped","reason":"No customer email"})
            continue
        code = fields.get("order_code", "FurnishFusion")
        ses.send_email(
            Source=SENDER, Destination={"ToAddresses":[recipient]},
            Message={"Subject":{"Data":f"Your FurnishFusion order {code}"},
                     "Body":{"Text":{"Data":f"Hello {fields.get('customer_name','Customer')},\n\nYour order {code} has been received.\nTotal: INR {fields.get('total','0')}\n\nThank you for choosing FurnishFusion."}}}
        )
        results.append({"status":"sent","order_code":code})
    return {"statusCode":200,"body":json.dumps(results)}
