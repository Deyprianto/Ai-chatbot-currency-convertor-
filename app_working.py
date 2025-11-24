# app_working.py
from flask import Flask, render_template_string, request, jsonify
from chatbot import CurrencyConverterBot

app = Flask(__name__)
bot = CurrencyConverterBot()

HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Currency Converter AI</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        body { font-family: 'Inter', sans-serif; background: linear-gradient(135deg, #1e3a8a 0%, #1e40af 50%, #3b82f6 100%); }
        .msg { max-width: 80%; padding: 12px 18px; border-radius: 20px; margin-bottom: 16px; animation: fadeIn 0.4s; }
        @keyframes fadeIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
        .typing span { display: inline-block; height: 8px; width: 8px; background: #60a5fa; border-radius: 50%; margin: 0 4px; animation: bounce 1.4s infinite; }
        .typing span:nth-child(2) { animation-delay: 0.2s; }
        .typing span:nth-child(3) { animation-delay: 0.4s; }
        @keyframes bounce { 0%,80%,100% { transform: translateY(0); } 40% { transform: translateY(-10px); } }
    </style>
</head>
<body class="min-h-screen flex items-center justify-center p-4">
    <div class="bg-white rounded-3xl shadow-2xl w-full max-w-lg overflow-hidden flex flex-col h-[90vh]">
        <!-- Header -->
        <div class="bg-gradient-to-r from-blue-600 to-indigo-700 text-white p-6 text-center">
            <h1 class="text-2xl font-bold">Currency Converter AI</h1>
            <p class="text-sm opacity-90 mt-1">Real-time • Bangladesh</p>
        </div>

        <!-- Quick Buttons -->
        <div class="flex gap-2 p-4 bg-gray-50 border-b overflow-x-auto">
            <button onclick="send('100 USD to BDT')" class="px-4 py-2 bg-blue-100 text-blue-700 rounded-full text-sm font-medium hover:bg-blue-200 transition whitespace-nowrap">100 USD → BDT</button>
            <button onclick="send('500 BDT to USD')" class="px-4 py-2 bg-indigo-100 text-indigo-700 rounded-full text-sm font-medium hover:bg-indigo-200 transition whitespace-nowrap">500 BDT → USD</button>
            <button onclick="send('50 EUR to BDT')" class="px-4 py-2 bg-purple-100 text-purple-700 rounded-full text-sm font-medium hover:bg-purple-200 transition whitespace-nowrap">50 EUR → BDT</button>
        </div>

        <!-- Messages -->
        <div id="messages" class="flex-1 overflow-y-auto p-6 space-y-4">
            <div class="msg bg-gray-100 text-gray-800 self-start">
                <strong>Hello!</strong><br>I'm your AI currency converter.<br>Try: "100 dollars to taka"
            </div>
        </div>

        <!-- Typing Indicator -->
        <div id="typing" class="p-4 hidden">
            <div class="msg bg-gray-100 inline-block"><span></span><span></span><span></span></div>
        </div>

        <!-- Input -->
        <div class="p-4 bg-gray-50 border-t">
            <div class="flex gap-3">
                <input type="text" id="input" placeholder="Ask currency conversion..." class="flex-1 px-5 py-3 rounded-full border border-gray-300 focus:outline-none focus:border-blue-500 text-gray-800" autofocus />
                <button id="sendBtn" class="bg-gradient-to-r from-blue-600 to-indigo-700 text-white px-6 py-3 rounded-full font-semibold hover:shadow-lg transition">
                    Send
                </button>
            </div>
        </div>
    </div>

    <script>
        const messages = document.getElementById('messages');
        const input = document.getElementById('input');
        const typing = document.getElementById('typing');

        function addMsg(text, isUser = false) {
            const div = document.createElement('div');
            div.className = `msg ${isUser ? 'bg-gradient-to-r from-blue-600 to-indigo-700 text-white self-end' : 'bg-gray-100 text-gray-800 self-start'}`;
            div.innerHTML = text.replace(/\\*\\*(.*?)\\*\\*/g, '<strong>$1</strong>');
            messages.appendChild(div);
            messages.scrollTop = messages.scrollHeight;
        }

        async function send(text = null) {
            const msg = text || input.value.trim();
            if (!msg) return;
            if (!text) input.value = '';
            addMsg(msg, true);
            typing.classList.remove('hidden');

            const res = await fetch('/chat', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({message: msg})
            });
            const data = await res.json();
            typing.classList.add('hidden');
            addMsg(data.response);
        }

        document.getElementById('sendBtn').onclick = () => send();
        input.addEventListener('keypress', e => e.key === 'Enter' && send());
        input.focus();
    </script>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML)

@app.route("/chat", methods=["POST"])
def chat():
    user_msg = request.json.get("message", "")
    reply = bot.reply(user_msg)
    return jsonify({"response": reply})

if __name__ == "__main__":
    print("\n" + "═"*60)
    print("   Currency Converter AI • Running on http://localhost:5000")
    print("═"*60 + "\n")
    app.run(host="0.0.0.0", port=5000, debug=False)