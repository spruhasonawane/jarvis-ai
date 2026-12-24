# 🤖 JARVIS – AI-Powered Desktop Assistant

**An intelligent, voice-enabled desktop assistant with gesture control, facial recognition, emotion detection, and smart automation.**

JARVIS is an AI-powered desktop assistant designed to make human-computer interaction more natural, intelligent, and interactive. It combines artificial intelligence, computer vision, voice processing, and automation into a unified desktop experience with a futuristic floating interface.

The system supports voice commands, hand gestures, facial recognition, conversational AI, emotion analysis, and smart environment control.

---

## ✨ Key Features

### 🧠 AI Conversational Assistant
- Intelligent conversations using Large Language Models (LLMs).
- Offline AI support through Ollama.
- Groq API integration as an alternative AI backend.
- Context-aware responses and AI-powered interactions.

### 🎙️ Voice Assistant
- Voice-based interaction and command execution.
- Text-to-speech responses.
- Customizable voice settings.
- Hands-free desktop interaction.

### 👁️ Face Recognition
- Facial recognition and identification.
- Camera-based face detection.
- Integration with the assistant's interaction system.

### 😊 Emotion Detection
- Real-time facial emotion analysis.
- Emotion-aware interaction capabilities.
- Computer vision-based facial expression detection.

### ✋ Gesture Control
- Hand gesture recognition using computer vision.
- Gesture-based interaction.
- Browser-based gesture detection using MediaPipe.

### 🏠 Smart Room Automation
- Smart environment interaction.
- Automation through integrated control modules.
- Extensible architecture for connecting smart devices.

### 🧠 AI Memory System
- Memory management for retaining relevant information.
- Personalized interaction support.
- Integration with the assistant's conversational workflow.

### 📅 Smart Scheduler
- Task scheduling and management.
- Automated scheduling capabilities.
- Extendable reminder functionality.

### 🖥️ Futuristic Floating Interface
- Cyberpunk-inspired desktop interface.
- Interactive dashboard.
- Real-time assistant status and controls.
- Voice assistant toggle and visual feedback.

---

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Backend | Flask, Flask-SocketIO |
| AI / LLM | Ollama, Groq API |
| Computer Vision | OpenCV, MediaPipe |
| Face Recognition | Face Recognition Module |
| Speech Processing | Speech Recognition, pyttsx3 |
| Frontend | HTML, CSS, JavaScript |
| Real-Time Communication | Socket.IO |
| Architecture | Modular Python Architecture |

---

## 📂 Project Structure

```text
JARVIS/
│
├── app.py
│
├── modules/
│   ├── __init__.py
│   ├── AIBrain.py
│   ├── FaceRecognitionModule.py
│   ├── EmotionDetector.py
│   ├── GestureController.py
│   ├── VoiceAssistant.py
│   ├── SmartRoom.py
│   ├── MemoryBank.py
│   └── JARVISScheduler.py
│
├── templates/
│   └── index.html
│
├── static/
│   ├── css/
│   ├── js/
│   └── images/
│
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

*Note: Update the structure according to the actual files and folders in your repository.*

---

## ⚙️ Installation & Setup

Follow these steps to run JARVIS locally.

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/JARVIS.git
```

### 2. Navigate to the Project Directory

```bash
cd JARVIS
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file in the root directory.

Add the required configuration:

```env
GROQ_API_KEY=your_groq_api_key
```

Keep your API keys private. Never upload your `.env` file to GitHub.

### 6. Configure Ollama (Optional)

For local AI processing, install Ollama and download a supported language model.

```bash
ollama pull llama3
```

Make sure Ollama is running before launching JARVIS.

### 7. Run the Application

```bash
python app.py
```

Open your browser and navigate to:

```text
http://127.0.0.1:5000
```

---

## 🔐 Security & Privacy

- API credentials should be stored in environment variables.
- Sensitive configuration files should be excluded from version control.
- Local AI processing can be used through Ollama.
- Camera and microphone access require appropriate permissions.

---

## 🚀 Future Enhancements

- Advanced multi-agent AI capabilities.
- Improved long-term conversational memory.
- More intelligent desktop automation.
- Integration with additional IoT devices.
- Enhanced real-time computer vision.
- Personalized AI interaction and adaptive responses.
- Expanded offline capabilities.

---

## 🎯 Project Objective

The primary objective of JARVIS is to explore how artificial intelligence, computer vision, natural language processing, and automation can work together to create a more intelligent and interactive desktop environment.

Rather than functioning as a simple chatbot, JARVIS aims to bring multiple intelligent capabilities together into a single assistant.

---

## 👩‍💻 Developer

**Spruha Sonawane**

Interested in Artificial Intelligence, Machine Learning, Deep Learning, Generative AI, and intelligent software systems.

---

## ⭐ Support

If you find this project interesting, consider giving the repository a ⭐ on GitHub!

**Built with curiosity, creativity, and a passion for AI.**
