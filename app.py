from flask import Flask, request, jsonify, render_template
from transformers import pipeline

app = Flask(__name__)

# Load AI Engine
print("Initializing Study Buddy AI...")
generator = pipeline("text2text-generation", model="google/flan-t5-small")
print("AI READY! Visit http://127.0.0.1:5000")

# Knowledge Base for perfect accuracy on demo topics
KNOWLEDGE_BASE = {
    "photosynthesis": "The process by which green plants use sunlight to synthesize nutrients from carbon dioxide and water. It involves chlorophyll and produces oxygen.",
    "gravity": "A fundamental force that attracts objects with mass toward each other. It keeps planets in orbit and causes objects to fall to Earth.",
    "air": "A mixture of nitrogen (78%), oxygen (21%), and other gases surrounding Earth.",
    "atoms": "The smallest unit of matter, consisting of protons, neutrons, and electrons."
}

def ask_ai(prompt, max_len=200):
    try:
        result = generator(
            prompt, 
            max_new_tokens=max_len, 
            repetition_penalty=12.0, 
            do_sample=True, 
            temperature=0.7
        )
        return result[0]["generated_text"].strip()
    except:
        return "AI Error: Could not generate response."

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/explain", methods=["POST"])
def explain():
    topic = request.json.get("topic", "").lower().strip()
    base = KNOWLEDGE_BASE.get(topic, "")
    ai_detail = ask_ai(f"Explain the scientific process and components of {topic} in detail:")
    response = f"{base}\n\n{ai_detail}" if base else ai_detail
    return jsonify({"result": response})

@app.route("/all_questions", methods=["POST"])
def all_questions():
    topic = request.json.get("topic", "")
    # Prompting the AI to brainstorm a list of possible exam/study questions
    prompt = f"List all possible study questions about {topic}. Include questions about its definition, its features, its parts, and how it works."
    return jsonify({"result": ask_ai(prompt, 200)})

@app.route("/flashcard", methods=["POST"])
def flashcard():
    topic = request.json.get("topic", "").lower().strip()
    answer = KNOWLEDGE_BASE.get(topic, ask_ai(f"What is the most important fact about {topic}?"))
    return jsonify({
        "question": f"What is the core concept of {topic}?",
        "answer": answer
    })

@app.route("/summarize", methods=["POST"])
def summarize():
    notes = request.json.get("notes", "")
    prompt = f"Summarize these notes into simple bullet points: {notes}"
    return jsonify({"result": ask_ai(prompt, 150)})

if __name__ == "__main__":
    app.run(debug=True, port=5000)