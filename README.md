# FurnishFusion - Flask + AWS starter

A responsive furniture marketplace demo based on the supplied problem statement.

## Features
- Customer registration, login and logout (passwords are hashed).
- Product catalogue, text search and category filter.
- Add to cart, update quantities and checkout.
- Order records stored in DynamoDB when AWS mode is enabled.
- SNS order event publishing and SES customer confirmation email (optional).
- Demo mode works locally without AWS credentials.

## 1. Run locally
```bash
python -m venv venv
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```
Keep `USE_AWS=false` for the first local run. Then start:
```bash
python app.py
```
Open http://127.0.0.1:5000

## 2. AWS configuration
1. Create DynamoDB tables:
   - `FurnishFusionUsers` with partition key `email` (String).
   - `FurnishFusionProducts` with partition key `id` (String).
   - `FurnishFusionOrders` with partition key `order_id` (String).
2. Add product records to `FurnishFusionProducts`. Each item should have `id`, `name`, `category`, `price`, and optionally `description` and `emoji`.
3. Create an SNS topic and subscribe the required admin email/endpoint.
4. Verify the sender email in Amazon SES. In SES sandbox mode, recipient addresses must also be verified.
5. Configure an IAM role/user with least-privilege access to the required DynamoDB actions (`GetItem`, `PutItem`, `Scan`), SNS `Publish`, and SES `SendEmail`.
6. Set the environment variables from `.env.example`, set `USE_AWS=true`, and provide AWS credentials through an IAM role (recommended on EC2) or your local AWS profile.

## 3. Important notes
- Do not commit `.env`, AWS access keys, or your Flask secret key.
- Demo mode stores demo users/orders in the browser session and is only for demonstration. Use DynamoDB for persistent multi-user data.
- The application currently sends SNS and SES notifications directly from Flask after checkout. If your assignment requires Lambda, connect the SNS topic to a Lambda function or move notification processing into Lambda. The current app does not deploy Lambda automatically.
- This is a student project starter, not a production-ready commerce system. Add payment gateway integration, inventory reservation/transactions, CSRF protection, stronger validation, monitoring and tests before real deployment.
- For EC2, use Gunicorn behind Nginx or an Application Load Balancer; do not use Flask's development server in production.
