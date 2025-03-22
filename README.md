# NFT Investment & Trading Platform

A comprehensive Django-based platform for NFT investments and trading. Users can buy/sell NFTs, invest in plans, earn profits, and withdraw earnings.

## Features

### Frontend (Landing Page)
- Modern UI showcasing NFTs & Investment Plans
- Dynamic NFT Listings (Fetched from Backend)
- User Signup & Login
- Live Price Updates for NFTs

### User Dashboard
- NFT Marketplace: Buy & Sell NFTs
- Investment Plans:
  - View available plans (Added by Admin)
  - Buy plans by uploading payment proof
  - Receive daily/weekly/monthly profits based on the plan
- Payment System:
  - Users see payment wallet details
  - Upload payment screenshot for manual approval
- Referral System (3 Levels):
  - Level 1 (10%), Level 2 (5%), Level 3 (2%)
- Withdrawal System:
  - Users request withdrawals
  - Admin manually approves & transfers funds

### Admin Panel
- NFT Management:
  - Add/Edit/Delete NFTs for buying & selling
- Investment Plans:
  - Add/Edit/Delete Investment Plans
- User Management:
  - Approve/Reject Payment Proofs
  - Approve/Reject Withdrawal Requests
- Transaction Management:
  - View all transactions (Buying, Selling, Withdrawals)

## Technology Stack

- **Backend**: Django, Django REST Framework
- **Frontend**: HTML, CSS, JavaScript
- **Database**: SQLite (default), can be configured for PostgreSQL/MySQL
- **Authentication**: Django Auth, django-allauth
- **Admin Panel**: Django Admin

## Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/nft-investment-platform.git
cd nft-investment-platform
```

2. Create a virtual environment and activate it:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run migrations:
```bash
python manage.py migrate
```

5. Create a superuser:
```bash
python manage.py createsuperuser
```

6. Run the development server:
```bash
python manage.py runserver
```

7. Access the site at http://127.0.0.1:8000/

## Project Structure

```
nft_investment_platform/
├── accounts/            # User accounts, profiles, and wallet management
├── marketplace/         # NFT marketplace functionality
├── investments/         # Investment plans and profit system
├── dashboard/           # User and admin dashboards
├── static/              # Static files (CSS, JS, images)
├── media/               # User-uploaded files
├── templates/           # HTML templates
└── nft_investment_platform/  # Project settings
```

## Configuration

### Environment Variables

Create a `.env` file in the project root with the following variables:

```
SECRET_KEY=your_secret_key
DEBUG=True
DATABASE_URL=sqlite:///db.sqlite3
EMAIL_HOST=smtp.example.com
EMAIL_PORT=587
EMAIL_HOST_USER=your_email@example.com
EMAIL_HOST_PASSWORD=your_email_password
EMAIL_USE_TLS=True
```

## Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgements

- [Django](https://www.djangoproject.com/)
- [Django REST Framework](https://www.django-rest-framework.org/)
- [Bootstrap](https://getbootstrap.com/)
- [Font Awesome](https://fontawesome.com/) 