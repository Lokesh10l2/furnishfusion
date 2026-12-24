# FurnishFusion — Cloud-Based Furniture Marketplace

FurnishFusion is a student project implementing a responsive furniture shopping website with Flask, separate Python modules, a JSON product catalogue, local SQLite persistence, and optional AWS notification integration.

## Features
- Customer registration, login, logout; password hashes are stored, never plain-text passwords.
- Furniture catalogue, product details, search, category filtering and price sorting.
- Session-based shopping bag with quantity updates.
- Checkout, order confirmation and personal order history.
- CSRF protection for forms.
- Local mode works without AWS credentials.
- Optional SNS order event publishing; an SNS-triggered Lambda sends customer confirmation through Amazon SES.

## Project structure
```text
FurnishFusion/
├── templates/          # HTML templates at repository root
├── static/             # CSS and JavaScript at repository root
├── app/
│   ├── routes/          # One Python file per route area
│   │   ├── auth.py
│   │   ├── cart.py
│   │   ├── main.py
│   │   ├── orders.py
│   │   └── products.py
│   ├── services/        # Business logic split into separate files
│   │   ├── cart_service.py
│   │   ├── catalog.py
│   │   └── notifications.py
│   ├── templates/       # HTML pages
│   ├── static/css/      # Styling
│   ├── static/js/       # Browser scripts
│   ├── db.py
│   └── __init__.py
├── aws/
│   ├── lambda_function.py
│   └── iam_policy.example.json
├── json/
│   ├── products.json
│   ├── categories.json
│   ├── app_config.json
│   ├── users.example.json
│   └── orders.example.json
├── tests/
├── .env.example
├── requirements.txt
└── run.py
```

## Run on Windows
1. Install Python 3.10 or later.
2. Extract the ZIP and open the `FurnishFusion_Built` folder in VS Code.
3. Open a terminal and run:
```powershell
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```
4. Edit `.env` and set a unique `SECRET_KEY`. Keep `USE_AWS=false` for local testing.
5. Start the site:
```powershell
py run.py
```
6. Open http://127.0.0.1:5000

## Run on macOS/Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python run.py
```

## AWS notification setup
1. Create an SNS topic named `FurnishFusionOrders` in the region configured by `AWS_REGION`.
2. Deploy `aws/lambda_function.py` as an AWS Lambda function. Add `SES_SENDER_EMAIL` and `AWS_REGION` environment variables to Lambda.
3. Subscribe the Lambda function to the SNS topic and grant SNS permission to invoke it.
4. Verify the sender address in Amazon SES. If SES is in sandbox mode, verify recipient addresses too.
5. Give the Flask runtime IAM role `sns:Publish` permission for the topic. Give the Lambda execution role `ses:SendEmail` permission.
6. Set `USE_AWS=true` and `SNS_TOPIC_ARN` in the Flask environment. Prefer IAM roles over long-lived access keys.

`aws/iam_policy.example.json` is a starting example. Replace `ACCOUNT_ID` and restrict resources to your own AWS resources. Do not commit real credentials.

## Tests
```bash
python -m unittest discover -s tests -v
```

## Notes and limitations
- SQLite is used for local development. For a multi-instance AWS deployment, migrate users and orders to DynamoDB and use shared session storage.
- The checkout is a demonstration flow; it does not collect payment or reserve inventory.
- Product data is loaded from `json/products.json`.
- The app does not create AWS resources automatically. Configure SNS, Lambda, SES and IAM in your AWS account.
- Use HTTPS, a strong secret key, secure cookies and a production WSGI server for deployment.


## Deployment
Deployment files are in `deploy/`:
- `render.yaml` — Render Blueprint configuration
- `Dockerfile` and `docker-compose.yml` — container deployment
- `gunicorn.conf.py` — production WSGI server settings
- `nginx.conf` — reverse-proxy example
- `deploy/README.md` — deployment instructions and production notes

For the easiest student demo deployment, use Render Blueprint and connect the GitHub repository. See `deploy/README.md` first.
