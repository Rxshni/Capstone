from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import psycopg2
from psycopg2.extras import RealDictCursor
import os
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
import requests
from datetime import datetime, timedelta

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'your-secret-key-change-this-in-production')

# Database configuration
DATABASE_URL = os.getenv('DATABASE_URL')
PREDICT_API_URL = 'https://dpe-production.up.railway.app/predict_xgb'
REVENUE_CURVE_API_URL = 'https://dpe-production.up.railway.app/revenue_curve'

SUPPORTED_ROUTES = [
    "DEL-BOM","DEL-BLR","BOM-MAA","CCU-DEL","HYD-BOM",
    "BLR-CCU","DEL-GOA","GOA-MAA","BLR-HYD","DEL-PNQ"
]

def get_db_connection():
    """Get database connection"""
    try:
        conn = psycopg2.connect(DATABASE_URL)
        return conn
    except Exception as e:
        print(f"Database connection error: {e}")
        return None

def init_db():
    """Initialize database tables"""
    if not DATABASE_URL:
        print("ERROR: DATABASE_URL is not set in .env file!")
        return False
    
    conn = get_db_connection()
    if conn:
        try:
            cur = conn.cursor()
            cur.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id SERIAL PRIMARY KEY,
                    email VARCHAR(255) UNIQUE NOT NULL,
                    password_hash VARCHAR(255) NOT NULL,
                    name VARCHAR(255) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            conn.commit()
            cur.close()
            conn.close()
            print("✓ Database table 'users' created successfully!")
            return True
        except Exception as e:
            print(f"ERROR creating table: {e}")
            if conn:
                conn.close()
            return False
    else:
        print("ERROR: Could not connect to database. Please check your DATABASE_URL in .env file.")
        return False

@app.route('/')
def index():
    """Home page"""
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page"""
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        conn = get_db_connection()
        if conn:
            cur = conn.cursor(cursor_factory=RealDictCursor)
            cur.execute('SELECT * FROM users WHERE email = %s', (email,))
            user = cur.fetchone()
            cur.close()
            conn.close()
            
            if user and check_password_hash(user['password_hash'], password):
                session['user_id'] = user['id']
                session['user_name'] = user['name']
                session['user_email'] = user['email']
                return redirect(url_for('dashboard'))
            else:
                flash('Invalid email or password. Please sign up first if you don\'t have an account.', 'error')
                return redirect(url_for('signup'))
    
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    """Sign up page"""
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        
        # Validation
        if not name or not email or not password:
            flash('All fields are required.', 'error')
            return render_template('signup.html')
        
        if len(password) < 6:
            flash('Password must be at least 6 characters long.', 'error')
            return render_template('signup.html')
        
        conn = get_db_connection()
        if conn:
            try:
                cur = conn.cursor()
                password_hash = generate_password_hash(password)
                cur.execute(
                    'INSERT INTO users (name, email, password_hash) VALUES (%s, %s, %s)',
                    (name, email, password_hash)
                )
                conn.commit()
                cur.close()
                conn.close()
                
                # Auto login after signup
                conn = get_db_connection()
                if conn:
                    cur = conn.cursor(cursor_factory=RealDictCursor)
                    cur.execute('SELECT * FROM users WHERE email = %s', (email,))
                    user = cur.fetchone()
                    cur.close()
                    conn.close()
                    
                    if user:
                        session['user_id'] = user['id']
                        session['user_name'] = user['name']
                        session['user_email'] = user['email']
                        flash(f'Welcome, {user["name"]}! Your account has been created successfully.', 'success')
                        return redirect(url_for('dashboard'))
                
                flash('Account created. Please login.', 'success')
                return redirect(url_for('login'))
            except psycopg2.IntegrityError:
                conn.rollback()
                cur.close()
                conn.close()
                flash('Email already exists. Please login instead.', 'error')
                return redirect(url_for('login'))
            except Exception as e:
                if conn:
                    conn.rollback()
                    if cur:
                        cur.close()
                    conn.close()
                flash(f'An error occurred: {str(e)}. Please try again.', 'error')
                return render_template('signup.html')
    
    return render_template('signup.html')

@app.route('/dashboard')
def dashboard():
    """Dashboard page"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    return render_template('dashboard.html', user_name=session.get('user_name'), supported_routes=SUPPORTED_ROUTES)

@app.route('/results')
def results():
    """Predictions results dashboard"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    return render_template('results.html', user_name=session.get('user_name'))

@app.route('/logout')
def logout():
    """Logout"""
    session.clear()
    return redirect(url_for('index'))

@app.route('/api/flight-info', methods=['POST'])
def get_flight_info():
    """Get weather and festival information for flight"""
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.get_json()
    from_location = data.get('from')
    to_location = data.get('to')
    departure_date = data.get('departure_date')
    if "(" in from_location:
        from_location = from_location.split("(")[0].strip()
    if "(" in to_location:
        to_location = to_location.split("(")[0].strip()

    
    if not all([from_location, to_location, departure_date]):
        return jsonify({'error': 'Missing required fields'}), 400
    
    try:
        # Parse departure date
        dep_date = datetime.strptime(departure_date, '%Y-%m-%d')
        today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        days_left = (dep_date - today).days
        
        # Get weather for destination (using OpenWeatherMap API)
        weather_info = get_weather(to_location, dep_date)
        
        # Check for festivals
        festival_info = check_festivals(dep_date)
        
        return jsonify({
            'days_left': days_left,
            'weather': weather_info,
            'festival': festival_info
        })
    except ValueError as e:
        return jsonify({'error': f'Invalid date format: {str(e)}'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/predict', methods=['POST'])
def run_prediction():
    """Proxy prediction request to external FastAPI services"""
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    payload = request.get_json()
    expected_fields = [
        "days_to_departure", "base_price", "competitor_price", "price_gap",
        "event_intensity", "google_trends_score", "social_sentiment",
        "fuel_price_index", "macro_demand_index", "airport_congestion",
        "weather_risk", "holiday_flag", "true_price_elasticity",
        "base_demand_strength", "route"
    ]
    missing = [field for field in expected_fields if field not in (payload or {})]
    if missing:
        return jsonify({'error': f'Missing fields: {", ".join(missing)}'}), 400
    
    route_code = (payload or {}).get('route')
    if route_code not in SUPPORTED_ROUTES:
        return jsonify({
            'error': 'Route not supported',
            'details': f"Supported routes: {', '.join(SUPPORTED_ROUTES)}"
        }), 400
    
    try:
        predict_resp = requests.post(PREDICT_API_URL, json=payload, timeout=20)
        revenue_resp = requests.post(REVENUE_CURVE_API_URL, json=payload, timeout=20)
    except requests.exceptions.RequestException as exc:
        return jsonify({'error': f'Upstream request failed: {exc}'}), 502
    
    if predict_resp.status_code != 200:
        return jsonify({'error': 'Prediction API error', 'details': predict_resp.text}), 502
    if revenue_resp.status_code != 200:
        return jsonify({'error': 'Revenue curve API error', 'details': revenue_resp.text}), 502
    
    predict_data = predict_resp.json()
    revenue_data = revenue_resp.json()
    
    return jsonify({
        'features': payload,
        'predict_xgb': predict_data,
        'revenue_curve': revenue_data
    })

def get_weather(location, date):
    """Get weather forecast for a location and date"""
    api_key = os.getenv('OPENWEATHER_API_KEY')
    
    if not api_key:
        return {
            'available': False,
            'message': 'Weather API key not configured'
        }
    
    try:
        # Get coordinates for location
        geo_url = "http://api.openweathermap.org/geo/1.0/direct"
        geo_params = {
            'q': location,
            'limit': 1,
            'appid': api_key
        }
        geo_response = requests.get(geo_url, params=geo_params, timeout=10)
        
        if geo_response.status_code != 200:
            error_data = geo_response.json() if geo_response.text else {}
            error_msg = error_data.get('message', f'HTTP {geo_response.status_code}')
            print(f"Weather API Geo Error: {error_msg}")
            return {
                'available': False,
                'message': f'Could not find location: {error_msg}'
            }
        
        geo_data = geo_response.json()
        if not geo_data:
            return {
                'available': False,
                'message': f'Location "{location}" not found. Please try a different format (e.g., "City, Country" or "City, State, Country")'
            }
        
        lat = geo_data[0]['lat']
        lon = geo_data[0]['lon']
        
        # Get weather forecast (5-day forecast)
        weather_url = "https://api.openweathermap.org/data/2.5/forecast"
        weather_params = {
            'lat': lat,
            'lon': lon,
            'appid': api_key,
            'units': 'metric'
        }
        weather_response = requests.get(weather_url, params=weather_params, timeout=10)
        
        if weather_response.status_code != 200:
            error_data = weather_response.json() if weather_response.text else {}
            error_msg = error_data.get('message', f'HTTP {weather_response.status_code}')
            print(f"Weather API Forecast Error: {error_msg}")
            return {
                'available': False,
                'message': f'Weather API error: {error_msg}. Your API key may need a few minutes to activate.'
            }
        
        weather_data = weather_response.json()
        # Find forecast closest to departure date
        target_date = date.date()
        closest_forecast = None
        min_diff = float('inf')
        
        for forecast in weather_data.get('list', []):
            forecast_date = datetime.fromtimestamp(forecast['dt']).date()
            diff = abs((forecast_date - target_date).days)
            if diff < min_diff:
                min_diff = diff
                closest_forecast = forecast
        
        if closest_forecast and min_diff <= 5:
            weather_main = closest_forecast['weather'][0]
            return {
                'available': True,
                'temperature': round(closest_forecast['main']['temp']),
                'description': weather_main['description'].title(),
                'icon': weather_main['icon'],
                'humidity': closest_forecast['main']['humidity'],
                'wind_speed': round(closest_forecast.get('wind', {}).get('speed', 0), 1)
            }
        
        return {
            'available': False,
            'message': f'Weather forecast not available for this date (forecast only available for next 5 days)'
        }
    except requests.exceptions.RequestException as e:
        print(f"Weather API Request Exception: {str(e)}")
        return {
            'available': False,
            'message': f'Network error: {str(e)}. Please check your internet connection.'
        }
    except Exception as e:
        print(f"Weather API General Exception: {str(e)}")
        return {
            'available': False,
            'message': f'Error fetching weather: {str(e)}'
        }

def check_festivals(date):
    """Check if date is near any festivals"""
    # Common festivals database (you can expand this)
    festivals = {
        (1, 1): "New Year's Day",
        (2, 14): "Valentine's Day",
        (3, 17): "St. Patrick's Day",
        (4, 1): "April Fool's Day",
        (5, 1): "Labor Day",
        (6, 1): "Children's Day",
        (7, 4): "Independence Day (US)",
        (10, 31): "Halloween",
        (11, 1): "All Saints' Day",
        (12, 25): "Christmas",
        (12, 31): "New Year's Eve",
    }
    
    # Check exact date
    month_day = (date.month, date.day)
    if month_day in festivals:
        return {
            'near_festival': True,
            'festival_name': festivals[month_day],
            'days_away': 0
        }
    
    # Check within 7 days
    for days_offset in range(1, 8):
        check_date = date + timedelta(days=days_offset)
        check_month_day = (check_date.month, check_date.day)
        if check_month_day in festivals:
            return {
                'near_festival': True,
                'festival_name': festivals[check_month_day],
                'days_away': days_offset
            }
        
        check_date = date - timedelta(days=days_offset)
        check_month_day = (check_date.month, check_date.day)
        if check_month_day in festivals:
            return {
                'near_festival': True,
                'festival_name': festivals[check_month_day],
                'days_away': -days_offset
            }
    
    return {
        'near_festival': False,
        'festival_name': None,
        'days_away': None
    }

@app.route('/init-db')
def init_db_route():
    """Manual database initialization route"""
    if init_db():
        return '<h1>Database initialized successfully!</h1><p>The users table has been created.</p><a href="/">Go to Home</a>'
    else:
        return '<h1>Database initialization failed!</h1><p>Please check your DATABASE_URL in .env file.</p><a href="/">Go to Home</a>'

@app.route('/test-weather')
def test_weather():
    """Test weather API connection"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    api_key = os.getenv('OPENWEATHER_API_KEY')
    if not api_key:
        return '<h1>API Key Not Found</h1><p>Please add OPENWEATHER_API_KEY to your .env file.</p>'
    
    # Test with a simple location
    test_location = "London, UK"
    try:
        geo_url = "http://api.openweathermap.org/geo/1.0/direct"
        geo_params = {
            'q': test_location,
            'limit': 1,
            'appid': api_key
        }
        geo_response = requests.get(geo_url, params=geo_params, timeout=10)
        
        result = f"<h1>Weather API Test</h1>"
        result += f"<p><strong>API Key:</strong> {api_key[:10]}...{api_key[-4:]}</p>"
        result += f"<p><strong>Test Location:</strong> {test_location}</p>"
        result += f"<p><strong>Geo API Status:</strong> {geo_response.status_code}</p>"
        
        if geo_response.status_code == 200:
            geo_data = geo_response.json()
            if geo_data:
                result += f"<p><strong>Location Found:</strong> {geo_data[0].get('name')}, {geo_data[0].get('country')}</p>"
                result += f"<p><strong>Coordinates:</strong> {geo_data[0].get('lat')}, {geo_data[0].get('lon')}</p>"
                
                # Test forecast
                weather_url = "https://api.openweathermap.org/data/2.5/forecast"
                weather_params = {
                    'lat': geo_data[0]['lat'],
                    'lon': geo_data[0]['lon'],
                    'appid': api_key,
                    'units': 'metric'
                }
                weather_response = requests.get(weather_url, params=weather_params, timeout=10)
                result += f"<p><strong>Forecast API Status:</strong> {weather_response.status_code}</p>"
                
                if weather_response.status_code == 200:
                    weather_data = weather_response.json()
                    result += f"<p><strong>Forecasts Available:</strong> {len(weather_data.get('list', []))}</p>"
                    result += "<p style='color: green;'><strong>✓ Weather API is working correctly!</strong></p>"
                else:
                    error_data = weather_response.json() if weather_response.text else {}
                    result += f"<p style='color: red;'><strong>✗ Forecast API Error:</strong> {error_data.get('message', 'Unknown error')}</p>"
            else:
                result += "<p style='color: red;'><strong>✗ Location not found</strong></p>"
        else:
            error_data = geo_response.json() if geo_response.text else {}
            result += f"<p style='color: red;'><strong>✗ Geo API Error:</strong> {error_data.get('message', 'Unknown error')}</p>"
            result += "<p><strong>Common issues:</strong></p>"
            result += "<ul>"
            result += "<li>API key may need a few minutes to activate after creation</li>"
            result += "<li>Check that your API key is correct</li>"
            result += "<li>Make sure you've restarted your Flask app after adding the key</li>"
            result += "</ul>"
        
        result += '<br><a href="/dashboard">← Back to Dashboard</a>'
        return result
    except Exception as e:
        return f'<h1>Error</h1><p>{str(e)}</p><a href="/dashboard">← Back to Dashboard</a>'

if __name__ == '__main__':
    print("=" * 50)
    print("Initializing database...")
    print("=" * 50)
    if init_db():
        print("\n✓ Database ready!")
    else:
        print("\n✗ Database initialization failed!")
        print("Please check your .env file and DATABASE_URL")
    print("=" * 50)
    print("Starting Flask application...")
    print("Visit http://localhost:5000/init-db to manually initialize database if needed")
    print("=" * 50)
    app.run(debug=True)

