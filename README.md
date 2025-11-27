# Airline Dynamic Pricing Engine

A Flask-based web application for airline companies to manage dynamic pricing strategies.

## Features

- Clean, aesthetic design with beige, white, and black themes
- Typewriter effect on hero section
- Scroll animations for content reveal
- User authentication (login/signup)
- Dashboard for logged-in users
- PostgreSQL database integration with Neon

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Create a `.env` file in the root directory:
```
DATABASE_URL=your-neon-database-url-here
SECRET_KEY=your-secret-key-here
OPENWEATHER_API_KEY=your-openweather-api-key-here (optional, for weather forecasts)
```

**Note:** To get weather forecasts, sign up for a free API key at [OpenWeatherMap](https://openweathermap.org/api). The weather feature will work without it but will show a message that the API key is not configured.

3. Run the application:
```bash
python app.py
```

4. Open your browser and navigate to `http://localhost:5000`

## Database Setup

### Automatic Initialization
The application will automatically attempt to create the necessary tables when you run `python app.py`.

### Manual Initialization
If the table wasn't created automatically, you can initialize it manually in two ways:

**Option 1: Using the initialization script**
```bash
python init_database.py
```

**Option 2: Using the web route**
1. Start the Flask application: `python app.py`
2. Visit `http://localhost:5000/init-db` in your browser

### Database URL Format
Make sure your `.env` file has the DATABASE_URL in the correct format:
```
DATABASE_URL=postgresql://username:password@host:port/database
```

For Neon databases, the URL typically looks like:
```
DATABASE_URL=postgresql://user:password@ep-xxx-xxx.us-east-2.aws.neon.tech/dbname?sslmode=require
```

### Verify Table Creation
After initialization, you should see a message confirming the `users` table was created. If you see an error, check:
1. Your `.env` file exists and has the correct DATABASE_URL
2. Your database is accessible
3. Your database credentials are correct

## Project Structure

```
Airlines/
├── app.py              # Main Flask application
├── requirements.txt    # Python dependencies
├── templates/          # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── signup.html
│   └── dashboard.html
└── README.md
```

