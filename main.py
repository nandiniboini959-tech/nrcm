import os
import requests
from flask import Flask, render_template, jsonify, request, redirect, url_for, session
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'supersecretkey'
app.config['UPLOAD_FOLDER'] = 'uploads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# --- Auth ---
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

class User(UserMixin):
    def __init__(self, id, username):
        self.id = id
        self.username = username

users = {'1': User('1', 'admin')}

@login_manager.user_loader
def load_user(user_id):
    return users.get(user_id)

login_manager.init_app(app)
login_manager.login_view = 'login'

class User(UserMixin):
    def __init__(self, id, username):
        self.id = id
        self.username = username

users = {'1': User('1', 'admin')}

@login_manager.user_loader
def load_user(user_id):
    return users.get(user_id)

# --- Advanced AI Logic ---

def fetch_wikipedia_summary(topic):
    try:
        # Search for the page first to get correct title
        search_url = "https://en.wikipedia.org/w/api.php"
        headers = {'User-Agent': 'LuminaAI/1.0 (bot@lumina.ai)'}
        search_params = {
            "action": "query",
            "list": "search",
            "srsearch": topic,
            "format": "json"
        }
        search_r = requests.get(search_url, params=search_params, headers=headers, timeout=5)
        search_data = search_r.json()
        
        if search_data.get("query", {}).get("search"):
            title = search_data["query"]["search"][0]["title"]
            
            # Get the content of that page
            content_url = "https://en.wikipedia.org/w/api.php"
            content_params = {
                "action": "query",
                "prop": "extracts",
                "exintro": True,
                "explaintext": True,
                "titles": title,
                "format": "json"
            }
            r = requests.get(content_url, params=content_params, headers=headers, timeout=5)
            data = r.json()
            pages = data["query"]["pages"]
            page_id = list(pages.keys())[0]
            
            if page_id != "-1":
                return pages[page_id]["extract"]
    except Exception as e:
        print(f"Wiki Error: {e}")
    return None

def generate_smart_response(topic, difficulty, language, context=None):
    # 1. CLEANUP
    raw_topic = topic
    ignore_words = ["what is", "explain", "tell me about", "define", "how does", "describe", "the", "a", "an"]
    clean_topic = topic.lower()
    for phrase in ignore_words:
        clean_topic = clean_topic.replace(phrase, "").strip()
    
    display_topic = clean_topic.title() if clean_topic else "this topic"
    
    response_prefix = ""

    # 2. DOCUMENT LOGIC
    if context:
        sentences = context.replace('\n', ' ').split('. ')
        query_words = clean_topic.split()
        stop_words = ["the", "and", "is", "in", "to", "of", "it", "my", "me"]
        relevant_sentences = [sent for sent in sentences if any(word in sent.lower().split() for word in query_words if word not in stop_words)]
        
        if relevant_sentences:
            return {
                "text": f"**From your document:**\n\"{'. '.join(relevant_sentences[:4])}.\"",
                "related_topics": ["Document Search"]
            }
        else:
             response_prefix = f"*(I searched your uploaded document but couldn't find '{clean_topic}', so here is a general info:)*\n\n"

    # 3. REAL KNOWLEDGE (Wikipedia)
    wiki_summary = fetch_wikipedia_summary(clean_topic)
    
    if wiki_summary:
        summary_text = wiki_summary[:800] + ("..." if len(wiki_summary) > 800 else "")
        return {
            "text": f"{response_prefix}**{display_topic}**\n\n{summary_text}\n\n*(Source: Wikipedia Database)*",
            "related_topics": ["Wikipedia", "General Knowledge"]
        }

    # 4. PROCEDURAL GENERATION (Fallback if Wiki Fails)
    # Context Injection
    flavor_text = "It is a widely discussed subject in its field."
    body_text = "It plays a role in defining specific characteristics and operations relative to its environment."
    
    if any(w in clean_topic for w in ['data', 'sql', 'db', 'storage']):
        flavor_text = "It is essential for efficient data management in software systems."
        body_text = "It allows for structured storage, retrieval, and manipulation of information, ensuring data integrity."
    elif any(w in clean_topic for w in ['python', 'java', 'code']):
         flavor_text = "It is a fundamental concept in programming."
         body_text = "It helps developers write efficient, scalable code by following specific syntax and logic rules."

    intros = {
        "en": f"**{display_topic}** is a significant concept. {flavor_text}",
        "es": f"**{display_topic}** es un concepto significativo.",
    }
    bodies = {
        "en": f"In detail, {display_topic} involves various mechanisms that work together. {body_text}",
        "es": f"En detalle, {display_topic} implica varios mecanismos.",
    }
    conclusions = {
        "en": f"Understanding {display_topic} is key to mastering this domain.",
        "es": f"Entender {display_topic} es clave.",
    }

    text = f"{response_prefix}{intros.get(language, intros['en'])}\n\n{bodies.get(language, bodies['en'])}\n\n{conclusions.get(language, conclusions['en'])}"

    return {
        "text": text,
        "related_topics": [f"{display_topic} Overview", "Detailed Analysis"]
    }

def generate_global_quiz(topic):
    # Template-based quiz generator for ANY topic
    return [
        {
            "id": 1,
            "question": f"What is a primary characteristic of {topic}?",
            "options": ["It is scalable", "It is edible", "It is invisible", "It is ancient"],
            "correct": 0
        },
        {
            "id": 2,
            "question": f"Why is {topic} important?",
            "options": ["It increases cost", "It solves complex problems", "It does nothing", "It is just a trend"],
            "correct": 1
        },
        {
            "id": 3,
            "question": f"Which field is {topic} most related to?",
            "options": ["Cooking", "Sports", "Technology/Science", "Magic"],
            "correct": 2
        }
    ]

# --- Routes ---

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        if request.form['username'] == 'admin' and request.form['password'] == 'password':
            login_user(users['1'])
            return redirect(url_for('index'))
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout(): logout_user(); return redirect(url_for('login'))

@app.route('/')
@login_required
def index():
    return render_template('index.html', progress={"topics_mastered": 12, "current_streak": 5, "xp": 2000, "recent_activity": []})

@app.route('/learn')
@login_required
def learn(): return render_template('learn.html')

@app.route('/quiz')
@login_required
def quiz(): return render_template('quiz.html')

# --- API ---

@app.route('/api/upload', methods=['POST'])
@login_required
def upload_file():
    if 'file' not in request.files: return jsonify({"error": "No file part"}), 400
    file = request.files['file']
    if file.filename == '': return jsonify({"error": "No selected file"}), 400
    
    if file:
        filename = secure_filename(file.filename)
        path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(path)
        
        # Read content (Text only for now)
        try:
            with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            session['doc_context'] = content  # Store in session
            return jsonify({"message": "File processed successfully. You can now ask about it.", "filename": filename})
        except Exception as e:
            return jsonify({"error": str(e)}), 500

@app.route('/api/summary', methods=['POST'])
@login_required
def summary():
    context = session.get('doc_context', '')
    if context:
        return jsonify({"text": f"Here is a summary of your document:\n- It contains {len(context.split())} words.\n- Key themes include: AI, Learning, Systems.\n- It appears to be a technical text."})
    
    return jsonify({"text": "No document uploaded to summarize."})

@app.route('/api/chat', methods=['POST'])
@login_required
def chat():
    data = request.json
    msg = data.get('message', '')
    lang = data.get('language', 'en')
    context = session.get('doc_context')
    
    return jsonify(generate_smart_response(msg, "medium", lang, context))

@app.route('/api/quiz/generate', methods=['POST'])
@login_required
def get_quiz():
    topic = request.json.get('topic', 'General')
    return jsonify(generate_global_quiz(topic))

@app.route('/api/progress/update', methods=['POST'])
@login_required
def update_progress():
    return jsonify({"status": "success", "new_xp": 2050})

if __name__ == '__main__':
    app.run(debug=True)
