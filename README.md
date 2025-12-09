# Gemini API Usage Dashboard

A comprehensive Django-based dashboard for tracking and visualizing Google Gemini API usage, including model access monitoring, quota tracking, error handling, and detailed daily logging.

## ✨ Features

- **🔑 API Key Management**: Securely store and manage multiple Gemini API keys with encryption
- **🤖 Model Access Tracking**: View which models each API key can access
- **📊 Quota Monitoring**: Real-time tracking of RPM, RPD, and TPM quotas with visual progress bars
- **⚠️ Quota Alerts**: Dedicated view for models that have exhausted their quotas
- **📈 Interactive Charts**: Beautiful Chart.js visualizations showing:
  - Daily request trends
  - Token usage over time
  - Usage breakdown by model
  - Error rate monitoring
- **🔴 Error Logging**: Comprehensive error tracking with severity levels and detailed stack traces
- **📝 Daily Logs**: Automatic daily log files with retention policy
- **🎨 Modern UI**: Dark theme with glassmorphism effects and smooth animations

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- pip

### Installation

1. **Clone or navigate to the project directory**:
```bash
cd "d:\NIOM\Codex project\gemini_tracker"
```

2. **Create a virtual environment**:
```bash
python -m venv venv
```

3. **Activate the virtual environment**:
```bash
# Windows
.\venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

4. **Install dependencies**:
```bash
pip install -r requirements.txt
```

5. **Create environment file**:
```bash
copy .env.example .env
```

Edit `.env` and set your Django secret key.

6. **Run database migrations**:
```bash
python manage.py migrate
```

7. **Create a superuser** (for Django admin):
```bash
python manage.py createsuperuser
```

8. **Collect static files**:
```bash
python manage.py collectstatic --no-input
```

9. **Run the development server**:
```bash
python manage.py runserver
```

10. **Access the dashboard**:
Open your browser and navigate to `http://localhost:8000`

## 📖 Usage Guide

### Adding an API Key

1. Navigate to the dashboard
2. Click "Add API Key" button
3. Enter a friendly name and your Gemini API key
4. Click "Save API Key"

### Syncing Models

After adding API keys, sync available models:

```bash
python manage.py sync_models
```

This command will:
- Fetch all available Gemini models for each API key
- Test which models each key can access
- Update the database with model information and capabilities

### Viewing Usage Data

- **Dashboard**: Overview of all metrics and recent activity
- **API Keys**: Manage your API keys and test connections
- **Model Access**: See which models each key can access
- **Quota Status**: Monitor quota usage with progress bars
- **Exhausted Quotas**: View models that hit quota limits
- **Usage Charts**: Interactive visualizations of usage trends
- **Error Logs**: Browse and filter error logs

### Daily Logs

All API interactions are logged to daily files in the `logs/` directory:
- Format: `gemini_usage_YYYY-MM-DD.log`
- Retention: 90 days (configurable in settings)
- Location: `d:\NIOM\Codex project\gemini_tracker\logs\`

Each log entry includes:
- Timestamp
- API key name
- Model used
- Status (success/error/rate_limit)
- Token count
- Response time
- Error details (if applicable)

## 🔧 Configuration

### Environment Variables

Edit `.env` file:

```env
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
LOG_RETENTION_DAYS=90
```

### Rate Limits

Default rate limits are configured in `config/settings.py`:

```python
GEMINI_DEFAULT_RATE_LIMITS = {
    'gemini-pro': {
        'rpm': 60,
        'tpm': 120000,
        'rpd': 1500,
    },
    # Add more models as needed
}
```

## 📁 Project Structure

```
gemini_tracker/
├── config/                 # Django settings and configuration
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── dashboard/              # Main dashboard app
│   ├── models.py          # Database models
│   ├── views.py           # View logic
│   ├── admin.py           # Django admin
│   ├── gemini_client.py   # Gemini API wrapper
│   ├── logging_handler.py # Custom logging
│   ├── templates/         # HTML templates
│   ├── static/            # CSS and JavaScript
│   └── management/        # Management commands
├── logs/                   # Daily log files (auto-created)
├── manage.py              # Django management script
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
└── README.md             # This file
```

## 🎨 Features Breakdown

### Security
- API keys are encrypted using Fernet encryption (based on Django SECRET_KEY)
- Only masked keys are displayed in the UI
- Secure password validation for admin users

### Error Handling
- Comprehensive try-catch blocks throughout
- Categorized errors (rate_limit, authentication, quota, etc.)
- Severity levels (low, medium, high, critical)
- Full stack traces captured for debugging

### Performance
- Database indexes on frequently queried fields
- Efficient QuerySet usage with select_related and prefetch_related
- Paginated error logs (50 per page)
- Auto-refresh charts every 60 seconds

### Logging
- Daily rotating log files
- Automatic cleanup of old logs
- Structured log format for easy parsing
- Separate loggers for Django and Gemini API

## 🛠️ Development

### Running Tests
```bash
python manage.py test dashboard
```

### Django Admin
Access the admin panel at `http://localhost:8000/admin/` with your superuser credentials.

### Management Commands

**Sync Models**:
```bash
python manage.py sync_models
```

**Create Database Backup**:
```bash
python manage.py dumpdata > backup.json
```

## 📊 API Endpoints

- `GET /api/usage-data/?days=30` - Get usage chart data

## 🤝 Contributing

This is a personal project, but suggestions and improvements are welcome!

## 📝 License

This project is for personal use.

## 🙏 Acknowledgments

- Django Framework
- Google Gemini API
- Chart.js for beautiful visualizations
- Inter font by Rasmus Andersson

## 📞 Support

For issues or questions:
1. Check the error logs in the dashboard
2. Review the daily log files in `logs/`
3. Check Django debug output in the console

## 🔮 Future Enhancements

- [ ] Export usage reports to CSV/PDF
- [ ] Email notifications for quota alerts
- [ ] Multi-user support with authentication
- [ ] API webhooks for external integrations
- [ ] Usage forecasting and predictions
- [ ] Compare usage across time periods
- [ ] Custom quota limits per API key
- [ ] Real-time WebSocket updates

---

**Built with ❤️ using Django and Chart.js**
