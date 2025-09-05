<p align="center"> <img src="assets/logo.png" alt="CodeXR Logo" width="200"/> </p> <h1 align="center">CodeXR</h1> <p align="center">🚀 Your Live AR/VR Developer Assistant powered by Gemini & Serper</p>

🌟 Overview

CodeXR is a cutting-edge AR/VR development assistant that combines AI-powered insights with a sleek, futuristic interface. Designed for developers, it provides real-time answers, code suggestions, and interactive guidance in the AR/VR space.

AI-backed query handling with Gemini + Serper

Personalized, secure user sessions

Advanced UI with neon gradients and smooth animations

Dockerized setup for easy deployment

🚀 Key Features
Feature Description
🔐 Secure Login Google OAuth + manual authentication using bcrypt
💾 User History Individual chat history stored per user (JSON-based, DB-ready)
🎨 Futuristic UI Neon gradients, animations, and modern AR/VR style
🤖 AI Integration Gemini & Serper for AR/VR queries and intelligent suggestions
🐳 Containerized Docker + docker-compose + CI/CD with GitHub Actions
🛠️ Installation & Setup

1. Clone the Repository
   git clone https://github.com/Urwashi0414/CodeXR-AR-VR-AI-Assistant
   cd CodeXR

2. Setup Environment Variables
   cp .env.example .env

# Fill in your API keys and Google OAuth credentials

3. Install Dependencies
   python -m pip install -r requirements.txt

4. Run the App

Start the authentication server:

python auth_server.py

Start the main Streamlit app:

streamlit run app.py

🐳 Running with Docker

Build the image:

docker build -t codexr .

Run the container:

docker run -p 8501:8501 --env-file .env codexr

📂 Project Structure
CodeXR/
├── app.py # Streamlit main application
├── auth_server.py # Flask OAuth backend
├── codexr/ # Core package (auth, LLM, utils, schema, etc.)
├── assets/ # Logos, icons, and UI assets
├── history/ # User-specific chat history
├── user_data/ # Manual login/signup storage
├── requirements.txt # Python dependencies
├── Dockerfile # Container setup
├── docker-compose.yml # Multi-container orchestration
└── .github/workflows/ # CI/CD pipeline

🤝 Contributing

Contributions are welcome! Here's how you can help:

Fork the repository

Create a new branch (git checkout -b feature/your-feature)

Commit your changes (git commit -m 'Add feature')

Push to your branch (git push origin feature/your-feature)

Open a Pull Request

For major features, please open an issue first to discuss your approach.

📜 License

MIT License © 2025 Urwashi Thombre

⚡ Extra Notes (Optional):

The project is designed with scalability in mind — easily switch JSON storage to a database.

The UI/UX is fully customizable; tweak themes, animations, and gradients from the assets folder.

Docker + CI/CD ensures rapid deployment and continuous integration.
