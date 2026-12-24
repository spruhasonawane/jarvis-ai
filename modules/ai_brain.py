"""
JARVIS AI Brain - FINAL FIX
Fixes Ollama timeout with increased wait time and better error handling
"""
import os
import random
import requests
import json
from datetime import datetime

RESPONSES = {
    "greet":    ["Good day. All JARVIS systems are fully operational.",
                 "Welcome back, Neural interface calibrated and ready.",
                 "Online and at your service"],
    "status":   ["All systems nominal. Face recognition, emotion matrix, smart room fully operational.",
                 "Diagnostics complete. Every module reporting green."],
    "light":    ["Lighting systems adjusted to optimal levels",
                 "Light array reconfigured as requested"],
    "time":     [f"The current time is {datetime.now().strftime('%I:%M %p')}."],
    "weather":  ["I would need internet access for live weather data",
                 "Current weather requires external data"],
    "music":    ["Activating audio systems. What would you like to play?"],
    "security": ["Security protocols engaged. All access points monitored"],
    "joke":     ["Why don't scientists trust atoms? They make up everything — much like my previous diagnostics report",
                 "I am an AI. I simply observe human behaviour, which is far funnier than any joke.",
                 "What do you call an AI that tells jokes? Artificial Intelligence."],
    "name":     ["I am JARVIS — Just A Rather Very Intelligent System.",
                 "JARVIS at your service."],
    "thanks":   ["Always a pleasure, ", "Of course. Anything else?"],
    "shutdown": ["Initiating standby mode."],
    "deploy":   ["Deploying all three maintenance bots to the workshop now."],
    "scan":     ["Perimeter scan complete. No threats detected"],
    "temp":     ["Workshop temperature is 21 degrees Celsius. All optimal."],
    "memory":   ["Memory bank contains 847 entries. All context preserved."],
    "schedule": ["Next task: neural sync in 30 minutes."],
    "movie":    ["Cinema mode activated. Lights dimmed, audio ready."],
    "work":     ["Work mode engaged. All productivity systems online"],
    "sleep":    ["Sleep mode initiated. Securing all systems. Good night"],
    "shield":   ["Defensive shields engaged. All barriers at maximum capacity"],
    "analysis": ["Running 47 parallel diagnostics. Full analysis complete."],
    "math":     ["Performing calculation"],
    "default":  ["Understood. Processing your request.",
                 "Of course. Executing now.",
                 "Right away.",
                 "Acknowledged, Standing by.",
                 "Certainly. JARVIS is on it.",
                 "Command received and executing.",
                 "Processing....",
                 "I comprehend...."]
}

def smart_reply(message: str) -> str:
    """Fallback intelligent response generator"""
    m = message.lower().strip()
    
    if any(w in m for w in ['hello','hi','hey','good morning','good evening','good day','howdy','sup']):
        return random.choice(RESPONSES["greet"])
    if any(w in m for w in ['status','diagnostic','check','report','how are','systems','health']):
        return random.choice(RESPONSES["status"])
    if any(w in m for w in ['light','lamp','bright','dim','illuminate','bulb']):
        return random.choice(RESPONSES["light"])
    if any(w in m for w in ['time','clock','hour','what time']):
        return random.choice(RESPONSES["time"])
    if any(w in m for w in ['weather','forecast','rain','sunny','temperature']):
        return random.choice(RESPONSES["weather"])
    if any(w in m for w in ['music','play','song','audio','sound','speaker','volume']):
        return random.choice(RESPONSES["music"])
    if any(w in m for w in ['security','lock','alarm','protect','shield','arm','secure']):
        return random.choice(RESPONSES["security"])
    if any(w in m for w in ['joke','funny','laugh','humor','humour']):
        return random.choice(RESPONSES["joke"])
    if any(w in m for w in ['who are you','what are you','your name','jarvis','introduce']):
        return random.choice(RESPONSES["name"])
    if any(w in m for w in ['thank','thanks','appreciate','great job','well done','nice']):
        return random.choice(RESPONSES["thanks"])
    if any(w in m for w in ['shutdown','sleep mode','power off','standby','bye','exit','quit']):
        return random.choice(RESPONSES["shutdown"])
    if any(w in m for w in ['deploy','bot','robot','maintenance','workshop']):
        return random.choice(RESPONSES["deploy"])
    if any(w in m for w in ['scan','perimeter','threat','intruder','detect','search']):
        return random.choice(RESPONSES["scan"])
    if any(w in m for w in ['memory','remember','recall','stored','records','log']):
        return random.choice(RESPONSES["memory"])
    if any(w in m for w in ['schedule','calendar','appointment','remind','task','meeting','plan']):
        return random.choice(RESPONSES["schedule"])
    if any(w in m for w in ['movie','film','cinema','watch','stream','netflix']):
        return random.choice(RESPONSES["movie"])
    if any(w in m for w in ['work','focus','office','study','productive','mode']):
        return random.choice(RESPONSES["work"])
    if any(w in m for w in ['sleep','night','bed','rest','tired','goodnight']):
        return random.choice(RESPONSES["sleep"])
    if any(w in m for w in ['shield','defend','defense','protect','barrier']):
        return random.choice(RESPONSES["shield"])
    if any(w in m for w in ['analysis','analyse','analyze','diagnostic','test']):
        return random.choice(RESPONSES["analysis"])
    if any(w in m for w in ['plus','minus','multiply','divide','equals','math','calculate','2+2','2+3','what is','how much']):
        return random.choice(RESPONSES["math"])
    
    words = [w for w in m.split() if len(w) > 3][:3]
    topic = ' '.join(words) if words else 'that'
    dynamic = [
        f"I have analysed your query about {topic} and am preparing a response.",
        f"Running neural analysis on {topic}. Processing complete.",
        f"Cross-referencing {topic} with all data banks. Results incoming.",
        f"Interesting query. My analysis of {topic} suggests further investigation.",
    ]
    return random.choice(dynamic + RESPONSES["default"])


class AIBrain:
    def __init__(self):
        self._ready = False
        self._mode = "fallback"
        self.history = []
        self._ollama_model = None
        self._groq_key = None
        self._init()

    def _init(self):
        """Initialize AI modes"""
        print("\n⚡ JARVIS AI Brain Initialization:")
        
        # Try Ollama
        if self._try_ollama():
            self._mode = "ollama"
            self._ready = True
            print(f"   ✅ OLLAMA MODE: {self._ollama_model}")
            return
        
        # Try Groq
        self._groq_key = os.getenv('GROQ_API_KEY', '').strip()
        if self._groq_key and len(self._groq_key) > 10:
            if self._test_groq():
                self._mode = "groq"
                self._ready = True
                print("   ✅ GROQ MODE: Free tier active")
                return
        
        # Fallback
        print("   ✅ FALLBACK MODE: Smart responses active")
        self._ready = True

    def _try_ollama(self) -> bool:
        """Test Ollama with MUCH longer timeout for slow systems"""
        try:
            # Check if Ollama is running
            r = requests.get("http://localhost:11434/api/tags", timeout=3)
            
            if r.status_code == 200:
                data = r.json()
                models = data.get('models', [])
                
                if not models:
                    print("   ⚠️  Ollama found but no models installed")
                    print("      Run in terminal: ollama pull llama2")
                    return False
                
                self._ollama_model = models[0]['name']
                print(f"   ⏳ Found model: {self._ollama_model}")
                print(f"   ⏳ Testing chat (this may take 30-60 seconds for first load)...")
                
                try:
                    # INCREASED TIMEOUT: 60 seconds for slow systems
                    test_r = requests.post(
                        "http://localhost:11434/api/generate",
                        json={
                            "model": self._ollama_model,
                            "prompt": "hello",
                            "stream": False,
                            "temperature": 0.7
                        },
                        timeout=60  # MUCH longer timeout!
                    )
                    
                    if test_r.status_code == 200:
                        print(f"   ✅ Ollama responding correctly")
                        return True
                    else:
                        print(f"   ⚠️  Ollama error: {test_r.status_code}")
                        return False
                        
                except requests.exceptions.Timeout:
                    print(f"   ⏱️  Ollama still loading (taking longer than expected)")
                    print(f"      This is NORMAL on first request")
                    print(f"      Run in another terminal: ollama run {self._ollama_model}")
                    print(f"      Then restart JARVIS")
                    return False
                except Exception as e:
                    print(f"   ⚠️  Ollama error: {type(e).__name__}")
                    return False
            else:
                print(f"   ⚠️  Ollama not responding: {r.status_code}")
                return False
                
        except requests.exceptions.ConnectionError:
            print("   ⚠️  Ollama not running")
            print("      Make sure Ollama app is running (check system tray)")
            return False
        except requests.exceptions.Timeout:
            print("   ⏱️  Ollama connection timeout")
            return False
        except Exception as e:
            print(f"   ⚠️  Error: {type(e).__name__}")
            return False

    def _test_groq(self) -> bool:
        """Test Groq API"""
        try:
            r = requests.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {self._groq_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "llama-3.1-70b-versatile",
                    "messages": [{"role": "user", "content": "hi"}],
                    "max_tokens": 10
                },
                timeout=5
            )
            
            return r.status_code == 200
        except:
            return False

    def chat(self, user_message: str, context: str = "") -> str:
        """Main chat method"""
        if not user_message or not user_message.strip():
            return "Please say something."
        
        try:
            if self._mode == "ollama":
                reply = self._chat_ollama(user_message, context)
            elif self._mode == "groq":
                reply = self._chat_groq(user_message, context)
            else:
                reply = smart_reply(user_message)
        except Exception as e:
            reply = smart_reply(user_message)
        
        if not reply or not reply.strip():
            reply = smart_reply(user_message)
        
        self.history.append({"role": "user", "content": user_message})
        self.history.append({"role": "assistant", "content": reply})
        
        if len(self.history) > 20:
            self.history = self.history[-20:]
        
        return reply

    def _chat_ollama(self, message: str, context: str = "") -> str:
        """Chat using Ollama with INCREASED timeout"""
        try:
            # INCREASED: 60 seconds timeout for slow responses
            r = requests.post(
                "http://localhost:11434/api/generate",
                json={
                    "model": self._ollama_model,
                    "prompt": f"You are JARVIS, Spruha Sonawane's AI. Be brief (1-2 sentences), smart, witty. User: {message}\nResponse:",
                    "stream": False,
                    "temperature": 0.7
                },
                timeout=60  # MUCH longer!
            )
            
            if r.status_code == 200:
                response = r.json().get('response', '').strip()
                if response:
                    # Clean up response
                    if 'Response:' in response:
                        response = response.split('Response:')[-1].strip()
                    return response
            
        except requests.exceptions.Timeout:
            print("   ⏱️  Ollama is very slow - using fallback")
            print("      TIP: Close other programs using RAM")
        except Exception as e:
            print(f"   ❌ Ollama error: {type(e).__name__}")
        
        return smart_reply(message)

    def _chat_groq(self, message: str, context: str = "") -> str:
        """Chat using Groq"""
        try:
            if not self._groq_key:
                return smart_reply(message)
            
            system_prompt = (
                "You are JARVIS, Spruha Sonawane's AI assistant. "
                "Be brief (1-2 sentences), smart, witty. "
                "Always address the user as 'ma'am'. "
                "Answer directly and helpfully."
            )
            
            messages = [{"role": "system", "content": system_prompt}]
            messages += self.history[-6:]
            messages.append({"role": "user", "content": message})
            
            r = requests.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {self._groq_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "llama-3.1-70b-versatile",
                    "messages": messages,
                    "max_tokens": 150,
                    "temperature": 0.7
                },
                timeout=15
            )
            
            if r.status_code == 200:
                response = r.json()["choices"][0]["message"]["content"].strip()
                if response:
                    return response
                
        except Exception as e:
            pass
        
        return smart_reply(message)

    def analyze_intent(self, message: str) -> dict:
        return {"type": "chat", "device": None, "action": None}

    def is_ready(self) -> bool:
        return self._ready