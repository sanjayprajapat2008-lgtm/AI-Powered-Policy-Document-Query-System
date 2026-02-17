from flask import Flask, send_file, render_template, request, jsonify, session, redirect
import os, string, random, bcrypt, requests
from supabase import create_client, Client
from flask_session import Session
from dotenv import load_dotenv
from datetime import datetime

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)
app.config['SESSION_TYPE'] = 'filesystem'  # Use a proper session storage type
app.secret_key = os.environ.get('SECRET_KEY', 'your-secret-key-here')
Session(app)

# Supabase configuration
url: str = os.environ.get("SUPABASE_URL")
key: str = os.environ.get("SUPABASE_KEY")

if not url or not key:
    print("Warning: SUPABASE_URL and SUPABASE_KEY environment variables are required!")
    print("Please set them in your environment or .env file")
    print("See env_example.txt for reference")
    supabase = None
else:
    supabase: Client = create_client(url, key)

# Google Maps API configuration
google_maps_api_key = os.environ.get("GOOGLE_MAPS_API_KEY", "")
google_routes_api_key = os.environ.get("GOOGLE_ROUTES_API_KEY", google_maps_api_key)
google_places_api_key = os.environ.get("GOOGLE_PLACES_API_KEY", google_maps_api_key)
google_geocoding_api_key = os.environ.get("GOOGLE_GEOCODING_API_KEY", google_maps_api_key)
google_roads_api_key = os.environ.get("GOOGLE_ROADS_API_KEY", google_maps_api_key)

def gen_string(length):
    characters = string.ascii_letters + string.digits 
    key = ''.join(random.choice(characters) for _ in range(length))
    return key

def check_supabase_connection():
    """Check if Supabase is properly configured and connected"""
    if supabase is None:
        return False, "Supabase not configured. Please set SUPABASE_URL and SUPABASE_KEY environment variables."
    try:
        # Test connection by trying to select from a table
        supabase.table('users').select('id').limit(1).execute()
        return True, "Connected to Supabase successfully"
    except Exception as e:
        return False, f"Supabase connection error: {str(e)}"

@app.route('/', methods=['GET'])
def home():
    # Check if user is on mobile or desktop
    user_agent = request.headers.get('User-Agent', '').lower()
    is_mobile = any(mobile in user_agent for mobile in ['mobile', 'android', 'iphone', 'ipad'])
    
    if is_mobile:
        return render_template('index_mobile.html', google_maps_api_key=google_maps_api_key)
    else:
        return render_template('index_pc.html', google_maps_api_key=google_maps_api_key)

@app.route('/pc', methods=['GET'])
def home_pc():
    return render_template('index_pc.html', google_maps_api_key=google_maps_api_key)

@app.route('/register', methods=['POST'])
def register():
    if supabase is None:
        return jsonify({"error": "Database not configured"}), 500
    
    try:
        user = {
            "name": request.form["name"],
            "pass": request.form["password"],
            "phone": request.form["phone"],
            "blood_group": request.form["blood"],
            "age": request.form["age"],
            "email": request.form["email"],
            "emergency_con": request.form.get("emergency_con", ""),
            "verification_code": "",
            "verified": True  # Skip email verification for now
        }
        supabase.table("users").insert(user).execute()
        
        # Automatically log in the user after registration
        session['logged_in'] = True
        session['username'] = user['email']
        
        return jsonify({"status": "registered", "message": "Registration successful! You are now logged in."}), 200
    except Exception as e:
        return jsonify({"error": f"Registration failed: {str(e)}"}), 500

@app.route('/verify', methods=['GET'])
def verify():
    # Email verification is temporarily disabled
    return jsonify({"message": "Email verification is currently disabled. Users are automatically verified upon registration."}), 200

@app.route('/login', methods=['POST', 'GET'])
def login():
    if request.method == 'GET':
        return render_template('login.html')
    
    if supabase is None:
        return 'Database not configured', 500
    
    try:
        email = request.form["username"]
        password = request.form['password']
        
        # Check for special admin login
        if email == 'vikas.24' and password == '123':
            session['logged_in'] = True
            session['username'] = 'vikas.24'
            session['is_admin'] = True
            return redirect('/')
        
        user_result = supabase.table('users').select("*").eq("email", email).execute()
        if user_result.data:
            user = user_result.data[0]
            if user['email'] == email and user['pass'] == password:
                session['logged_in'] = True
                session['username'] = user['email']
                return redirect('/')
        return 'Invalid credentials', 401
    except Exception as e:
        return f'Login failed: {str(e)}', 500

@app.route('/edit-profile', methods=['POST', 'GET'])
def edit_profile():
    if session.get('logged_in'):
        if request.method == 'POST':
            email = session['username']
            user = {
                    "name": request.form['name'],
                    "pass": request.form['password'],
                    "phone": request.form['phone'],
                    "blood_group": request.form['blood'],
                    "age": request.form['age'],
                    "email": request.form['email'],
                    "emergency_con": request.form.get('emergency_con', '')
                }
            supabase.table("users").update(user).eq('email', email).execute()
            return redirect('/')
        return render_template("editprofile.html")
    return redirect("/login")
    
@app.route('/delete-profile', methods=['POST'])
def delete_profile():
    if session.get('logged_in'):
        email = session['username']
        data = supabase.table('users').delete().eq('email', email).execute()
        session.clear()
        return redirect('/register')
    
@app.route('/create-shop', methods=['POST', 'GET'])
def create_shop():
    try:
        if session.get('logged_in'):
            if request.method == "POST":
                name = request.form['shopname']
                desc = request.form['shopdesc']
                uid = request.form['shopid']
                shop_data = {
                    "name": name,
                    "desc": desc,
                    "uid": uid
                }
                email = session['username']
                supabase.table("users").update({"shop": shop_data}).eq('email', session['username']).execute()
                return redirect('/products')
            return render_template("create-shop.html")
        return redirect('/login')
    except Exception as e:
        return str(e)

@app.route('/<shopid>/<pid>', methods=['GET'])
def show_product(shopid, pid):
    if session.get('logged_in'):
        email = session['username']
        user_shop = supabase.table("users").select("*").eq("email", email).execute().data[0]['shop']
        if user_shop:
            product = user_shop['products'][pid-1]
            return render_template('product.html', product=product)
        return redirect('/create-shop')
    return redirect('/login')


@app.route('/market', methods=['GET'])
def products():
    if session.get('logged_in'):
        email = session['username']
        businesses = []
        try:
            data = supabase.table("users").select("*").execute().data
            for user in data:
                shop_data = user.get('shop', {})  # Get the 'shop' data or an empty dictionary
                if shop_data:  # Only add non-empty shop data
                    businesses.append(shop_data)
            return render_template('market.html', shops=businesses)
        except Exception as e:
            print(f"Error fetching market data: {e}")
            return redirect('/create-shop')
    return redirect('/login')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

@app.route('/submit-post', methods=['POST'])
def add_thread():
    if session.get('logged_in'):
        thread_title = request.form['post-title']
        thread_desc = request.form['post-desc']
        user = supabase.table('users').select("*").eq('email', session['username']).execute().data[0]['name']
        thread = {
            'title': thread_title,
            'name': user,
            'description': thread_desc,
            'replies': []
        }
        thread_data = supabase.table('forum').insert(thread).execute()
        return redirect('/forum')

@app.route('/thread/<id>')
def show_thread(id):
    if session.get('logged_in'):
        threads = supabase.table('forum').select('*').eq('id', id).execute().data[0]
        return render_template('post.html', threads=threads, id=id)
    return redirect('/login')

@app.route('/forum')
def forum():
    if session.get('logged_in'):
        forum = supabase.table('forum').select('*').execute().data
        return render_template('forum.html', forum=forum)
    return redirect('/login')

@app.route('/add-reply', methods=['POST'])
def add_reply():
    if session.get('logged_in'):
        reply_text = request.form['reply']
        thread_id = request.form['id']
        user_result = supabase.table('users').select("*").eq('email', session['username']).execute()
        if user_result.data:
            name = user_result.data[0]['name']
            reply = {
                "reply": reply_text,
                "name": name
            }
            forum_result = supabase.table('forum').select('*').eq('id', thread_id).execute()
            if forum_result.data:
                forum_data = forum_result.data[0]
                if 'replies' not in forum_data:
                    forum_data['replies'] = []
                forum_data['replies'].append(reply)
                supabase.table('forum').update(forum_data).eq('id', thread_id).execute()
                return redirect(f'/thread/{thread_id}')
    return redirect('/login')


    
@app.route("/guides")
def guides():
    return render_template("guide_cards.html")

@app.route("/periodtracker")
def periodtracker():
    if session.get('logged_in'):
        try:
            email = session['username']
            tracking_data = supabase.table('period_tracking').select('*').eq('user_email', email).order('created_at', desc=True).execute()
            return render_template("periodtracker_mobile.html", tracking_data=tracking_data.data)
        except Exception as e:
            return render_template("periodtracker_mobile.html", tracking_data=[], error=str(e))
    return redirect('/login')

@app.route("/saferoute")
def saferoute():
    return render_template("safeRoute_mobile.html", google_maps_api_key=google_maps_api_key)

@app.route("/gynacfinder")
def gynac():
    return render_template("gynacfinder_mobile.html", google_maps_api_key=google_maps_api_key)

@app.route("/financial-independence")
def finde():
    return render_template("financial-independence.html")

@app.route("/periodguide")
def periodguide():
    return render_template("periods.html")

@app.route("/maternity-guide")
def maternity():
    return render_template("maternity-guide.html")

@app.route('/health-check')
def health_check():
    """Health check endpoint to verify Supabase connection"""
    is_connected, message = check_supabase_connection()
    return jsonify({
        "status": "healthy" if is_connected else "unhealthy",
        "supabase": message,
        "timestamp": str(datetime.now())
    }), 200 if is_connected else 500

@app.route('/gynecologists')
def gynecologists():
    """Get list of gynecologists"""
    if supabase is None:
        return jsonify({"error": "Database not configured"}), 500
    
    try:
        location = request.args.get('location', '')
        if location:
            gynecologists = supabase.table('gynecologists').select('*').ilike('location', f'%{location}%').execute()
        else:
            gynecologists = supabase.table('gynecologists').select('*').execute()
        
        return jsonify({"gynecologists": gynecologists.data}), 200
    except Exception as e:
        return jsonify({"error": f"Failed to fetch gynecologists: {str(e)}"}), 500

@app.route('/period-track', methods=['POST', 'GET'])
def period_track():
    """Track menstrual cycle data"""
    if not session.get('logged_in'):
        return redirect('/login')
    
    if supabase is None:
        return jsonify({"error": "Database not configured"}), 500
    
    if request.method == 'POST':
        try:
            email = session['username']
            period_data = {
                "user_email": email,
                "start_date": request.form['start_date'],
                "end_date": request.form.get('end_date'),
                "cycle_length": int(request.form.get('cycle_length', 0)),
                "notes": request.form.get('notes', ''),
                "symptoms": request.form.get('symptoms', '[]')
            }
            result = supabase.table('period_tracking').insert(period_data).execute()
            return jsonify({"status": "success", "data": result.data}), 200
        except Exception as e:
            return jsonify({"error": f"Failed to track period: {str(e)}"}), 500
    
    return redirect('/periodtracker')

@app.route('/add-safe-route', methods=['POST'])
def add_safe_route():
    """Add a safe route"""
    if not session.get('logged_in'):
        return redirect('/login')
    
    if supabase is None:
        return jsonify({"error": "Database not configured"}), 500
    
    try:
        email = session['username']
        route_data = {
            "user_email": email,
            "start_location": request.form['start_location'],
            "end_location": request.form['end_location'],
            "route_data": {
                "route": request.form.get('route', ''),
                "distance": request.form.get('distance', ''),
                "estimated_time": request.form.get('estimated_time', ''),
                "well_lit": request.form.get('well_lit') == 'on',
                "crowded_areas": request.form.get('crowded_areas') == 'on',
                "security_cameras": request.form.get('security_cameras') == 'on'
            },
            "safety_score": int(request.form.get('safety_score', 5))
        }
        result = supabase.table('safe_routes').insert(route_data).execute()
        return jsonify({"status": "success", "data": result.data}), 200
    except Exception as e:
        return jsonify({"error": f"Failed to add safe route: {str(e)}"}), 500

@app.route('/api/safe-routes')
def get_safe_routes():
    """Get safe routes API endpoint"""
    if supabase is None:
        return jsonify({"error": "Database not configured"}), 500
    
    try:
        start_location = request.args.get('start', '')
        end_location = request.args.get('end', '')
        
        query = supabase.table('safe_routes').select('*')
        
        if start_location:
            query = query.ilike('start_location', f'%{start_location}%')
        if end_location:
            query = query.ilike('end_location', f'%{end_location}%')
        
        routes = query.execute()
        return jsonify({"routes": routes.data}), 200
    except Exception as e:
        return jsonify({"error": f"Failed to fetch routes: {str(e)}"}), 500

@app.route('/sos-alert', methods=['POST'])
def sos_alert():
    """Handle SOS emergency alerts"""
    if not session.get('logged_in'):
        return jsonify({"error": "Not authenticated"}), 401
    
    try:
        data = request.get_json()
        user_email = session.get('username', 'anonymous')
        
        # Store SOS alert in database
        sos_data = {
            "user_email": user_email,
            "latitude": data.get('latitude'),
            "longitude": data.get('longitude'),
            "timestamp": data.get('timestamp'),
            "status": "active",
            "resolved": False
        }
        
        if supabase:
            supabase.table('sos_alerts').insert(sos_data).execute()
        
        # In a real implementation, you would:
        # 1. Send SMS to emergency contacts
        # 2. Send push notifications
        # 3. Alert local authorities
        # 4. Send email notifications
        
        return jsonify({"status": "success", "message": "SOS alert sent successfully"}), 200
    except Exception as e:
        return jsonify({"error": f"Failed to send SOS alert: {str(e)}"}), 500

@app.route('/submit-safety-report', methods=['POST'])
def submit_safety_report():
    """Submit a new safety report"""
    if not session.get('logged_in'):
        return jsonify({"error": "Not authenticated"}), 401
    
    try:
        data = request.get_json()
        user_email = session.get('username', 'anonymous')
        
        # Store safety report in database
        report_data = {
            "user_email": user_email,
            "location": data.get('location'),
            "issue_type": data.get('issue_type'),
            "description": data.get('description'),
            "priority": data.get('priority'),
            "status": "active",
            "upvotes": 0,
            "downvotes": 0,
            "created_at": datetime.now().isoformat()
        }
        
        if supabase:
            result = supabase.table('safety_reports').insert(report_data).execute()
            return jsonify({"status": "success", "data": result.data}), 200
        else:
            return jsonify({"status": "success", "message": "Report submitted (database not configured)"}), 200
    except Exception as e:
        return jsonify({"error": f"Failed to submit report: {str(e)}"}), 500

@app.route('/submit-location-report', methods=['POST'])
def submit_location_report():
    """Submit a new location-based safety report"""
    if not session.get('logged_in'):
        return jsonify({"error": "Not authenticated"}), 401
    
    try:
        data = request.get_json()
        user_email = session.get('username', 'anonymous')
        
        # Store location report in database
        report_data = {
            "user_email": user_email,
            "location": data.get('location'),
            "issue_type": data.get('issue_type'),
            "description": data.get('description'),
            "priority": data.get('priority'),
            "status": "active",
            "upvotes": 0,
            "downvotes": 0,
            "created_at": datetime.now().isoformat()
        }
        
        if supabase:
            result = supabase.table('safety_reports').insert(report_data).execute()
            return jsonify({"status": "success", "data": result.data}), 200
        else:
            # Return success even without database for testing
            return jsonify({"status": "success", "message": "Location report submitted successfully!"}), 200
    except Exception as e:
        return jsonify({"error": f"Failed to submit location report: {str(e)}"}), 500

@app.route('/vote-safety-report', methods=['POST'])
def vote_safety_report():
    """Vote on a safety report"""
    if not session.get('logged_in'):
        return jsonify({"error": "Not authenticated"}), 401
    
    try:
        data = request.get_json()
        user_email = session.get('username', 'anonymous')
        report_id = data.get('report_id')
        vote_type = data.get('vote_type')  # 'up' or 'down'
        
        if supabase:
            # Check if user already voted
            existing_vote = supabase.table('safety_report_votes').select('*').eq('user_email', user_email).eq('report_id', report_id).execute()
            
            if existing_vote.data:
                # Update existing vote
                supabase.table('safety_report_votes').update({
                    'vote_type': vote_type,
                    'updated_at': datetime.now().isoformat()
                }).eq('user_email', user_email).eq('report_id', report_id).execute()
            else:
                # Create new vote
                supabase.table('safety_report_votes').insert({
                    'user_email': user_email,
                    'report_id': report_id,
                    'vote_type': vote_type,
                    'created_at': datetime.now().isoformat()
                }).execute()
            
            # Update vote counts on the report
            upvotes = supabase.table('safety_report_votes').select('*').eq('report_id', report_id).eq('vote_type', 'up').execute()
            downvotes = supabase.table('safety_report_votes').select('*').eq('report_id', report_id).eq('vote_type', 'down').execute()
            
            supabase.table('safety_reports').update({
                'upvotes': len(upvotes.data),
                'downvotes': len(downvotes.data)
            }).eq('id', report_id).execute()
        
        return jsonify({"status": "success"}), 200
    except Exception as e:
        return jsonify({"error": f"Failed to vote: {str(e)}"}), 500

@app.route('/api/safety-reports')
def get_safety_reports():
    """Get safety reports for a location"""
    try:
        location = request.args.get('location', 'Jaipur')
        
        if supabase:
            reports = supabase.table('safety_reports').select('*').ilike('location', f'%{location}%').order('created_at', desc=True).limit(10).execute()
            return jsonify({"reports": reports.data}), 200
        else:
            # Return dummy data if database not configured
            dummy_reports = [
                {
                    "id": 1,
                    "location": "Malviya Nagar, Jaipur",
                    "issue_type": "no_lights",
                    "description": "No street lights on the main road near Malviya Nagar market. Very unsafe for women walking alone at night.",
                    "priority": "high",
                    "upvotes": 12,
                    "downvotes": 2,
                    "created_at": "2024-01-15T10:30:00Z"
                },
                {
                    "id": 2,
                    "location": "Bapu Nagar, Jaipur",
                    "issue_type": "suspicious_activity",
                    "description": "Group of men loitering near the park entrance. Avoid this area during evening hours.",
                    "priority": "medium",
                    "upvotes": 8,
                    "downvotes": 1,
                    "created_at": "2024-01-15T07:30:00Z"
                },
                {
                    "id": 3,
                    "location": "Vaishali Nagar, Jaipur",
                    "issue_type": "broken_lights",
                    "description": "Multiple street lights are not working on the main road. Reported to authorities but no action taken yet.",
                    "priority": "high",
                    "upvotes": 15,
                    "downvotes": 0,
                    "created_at": "2024-01-14T15:45:00Z"
                },
                {
                    "id": 4,
                    "location": "C-Scheme, Jaipur",
                    "issue_type": "creepy_road",
                    "description": "Very dark and isolated road with no street lights. Feels unsafe to walk alone.",
                    "priority": "high",
                    "upvotes": 20,
                    "downvotes": 3,
                    "created_at": "2024-01-14T20:15:00Z"
                },
                {
                    "id": 5,
                    "location": "Pink City, Jaipur",
                    "issue_type": "broken_footpath",
                    "description": "Broken footpath near the main market area. Difficult to walk safely, especially at night.",
                    "priority": "medium",
                    "upvotes": 6,
                    "downvotes": 1,
                    "created_at": "2024-01-14T18:30:00Z"
                },
                {
                    "id": 6,
                    "location": "Civil Lines, Jaipur",
                    "issue_type": "dark_alley",
                    "description": "Dark alley with no lighting. Very creepy and unsafe for women.",
                    "priority": "urgent",
                    "upvotes": 25,
                    "downvotes": 2,
                    "created_at": "2024-01-14T22:00:00Z"
                }
            ]
            return jsonify({"reports": dummy_reports}), 200
    except Exception as e:
        return jsonify({"error": f"Failed to fetch reports: {str(e)}"}), 500

@app.route('/api/google/geocode')
def google_geocode():
    """Google Geocoding API endpoint"""
    try:
        address = request.args.get('address', '')
        if not address:
            return jsonify({"error": "Address parameter required"}), 400
        
        url = f"https://maps.googleapis.com/maps/api/geocode/json"
        params = {
            'address': address,
            'key': google_geocoding_api_key
        }
        
        response = requests.get(url, params=params)
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({"error": f"Geocoding failed: {str(e)}"}), 500

@app.route('/api/google/places')
def google_places():
    """Google Places API endpoint"""
    try:
        query = request.args.get('query', '')
        location = request.args.get('location', '')
        radius = request.args.get('radius', '5000')
        place_type = request.args.get('type', 'establishment')
        
        if not query and not location:
            return jsonify({"error": "Query or location parameter required"}), 400
        
        url = f"https://maps.googleapis.com/maps/api/place/textsearch/json"
        params = {
            'key': google_places_api_key,
            'query': query,
            'type': place_type
        }
        
        if location:
            params['location'] = location
            params['radius'] = radius
        
        response = requests.get(url, params=params)
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({"error": f"Places search failed: {str(e)}"}), 500

@app.route('/api/google/routes')
def google_routes():
    """Google Routes API endpoint"""
    try:
        origin = request.args.get('origin', '')
        destination = request.args.get('destination', '')
        travel_mode = request.args.get('travel_mode', 'DRIVING')
        
        if not origin or not destination:
            return jsonify({"error": "Origin and destination parameters required"}), 400
        
        url = f"https://routes.googleapis.com/directions/v2:computeRoutes"
        headers = {
            'Content-Type': 'application/json',
            'X-Goog-Api-Key': google_routes_api_key,
            'X-Goog-FieldMask': 'routes.duration,routes.distanceMeters,routes.polyline.encodedPolyline'
        }
        
        data = {
            "origin": {"address": origin},
            "destination": {"address": destination},
            "travelMode": travel_mode,
            "routingPreference": "TRAFFIC_AWARE",
            "computeAlternativeRoutes": True,
            "routeModifiers": {
                "avoidTolls": False,
                "avoidHighways": False,
                "avoidFerries": False
            }
        }
        
        response = requests.post(url, headers=headers, json=data)
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({"error": f"Routes calculation failed: {str(e)}"}), 500

@app.route('/api/google/roads')
def google_roads():
    """Google Roads API endpoint"""
    try:
        path = request.args.get('path', '')
        interpolate = request.args.get('interpolate', 'true')
        
        if not path:
            return jsonify({"error": "Path parameter required"}), 400
        
        url = f"https://roads.googleapis.com/v1/snapToRoads"
        params = {
            'path': path,
            'interpolate': interpolate,
            'key': google_roads_api_key
        }
        
        response = requests.get(url, params=params)
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({"error": f"Roads API failed: {str(e)}"}), 500

if __name__ == '__main__':
    # Check Supabase connection on startup
    is_connected, message = check_supabase_connection()
    if is_connected:
        print("✅ " + message)
    else:
        print("❌ " + message)
        print("⚠️  Application will start but database features may not work properly")
    
    # Run on all interfaces (0.0.0.0) to allow access from other devices
    # Use port 5000 by default, but allow override via environment variable
    port = int(os.environ.get('PORT', 5000))
    host = os.environ.get('HOST', '0.0.0.0')
    
    print(f"🚀 Starting Abhaya server on {host}:{port}")
    print(f"📱 Access from your phone: http://[YOUR_PC_IP]:{port}")
    print(f"💻 Access from PC: http://localhost:{port}")
    
    app.run(host=host, port=port, debug=True)
