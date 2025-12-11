# VEGA SOL - Multi-Model Code Generator

> Generate production-ready code using multiple AI models from OpenRouter and custom local servers

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Docker](https://img.shields.io/badge/docker-ready-brightgreen.svg)
![Node](https://img.shields.io/badge/node-18+-green.svg)
![Python](https://img.shields.io/badge/python-3.11+-blue.svg)

---

## ✨ Features

- 🤖 **Multi-Model Support** - OpenRouter cloud models + local LLM servers (Ollama, LM Studio)
- 🎨 **Modern UI** - Beautiful React interface with dark mode
- 🔒 **Secure** - Encrypted API key storage
- 🐳 **Docker Ready** - One-command deployment
- 📱 **Responsive** - Works on desktop and mobile
- ⚡ **Fast** - Optimized build with code splitting
- 🛠️ **Customizable** - Easy to extend and modify

---

## 🚀 Quick Start

### Option 1: Docker (Recommended)

```bash
# Clone repository
git clone <your-repo-url>
cd VEGA-SOL

# Deploy with Docker
docker-compose up -d --build

# Access application
# Frontend: http://localhost:2808
# Backend API: http://localhost:9991
```

### Option 2: Manual Setup

**Backend:**
```bash
cd app/backend
pip install -r requirements.txt
python server.py
```

**Frontend:**
```bash
cd app/frontend
npm install
npm start
```

---

## 📦 Tech Stack

### Frontend
- **React 18** - UI framework
- **Tailwind CSS** - Styling
- **shadcn/ui** - Component library
- **Axios** - HTTP client
- **React Router** - Navigation
- **Lucide Icons** - Icon library

### Backend
- **FastAPI** - Python API framework
- **SQLite** - Database
- **Cryptography** - Encryption
- **Axios** - External API calls
- **Uvicorn** - ASGI server

### DevOps
- **Docker** - Containerization
- **Nginx** - Production web server
- **GitHub Actions** - CI/CD (optional)

---

## 🎯 Usage

### 1. Configure API Keys

Navigate to **Settings** → Add your OpenRouter API key

### 2. Select Models

Go to **Models** → Enable your preferred AI models

### 3. Generate Code

1. Describe your project
2. Answer configuration questions (or use auto-fill)
3. Generate production-ready code
4. Download or copy generated files

---

## 🐳 Docker Deployment

```bash
# Build and start
docker-compose up -d --build

# View logs
docker-compose logs -f

# Stop containers
docker-compose down

# Restart
docker-compose restart
```

**Containers:**
- `vega-sol-backend` - Backend API (Port 9991)
- `vega-sol-frontend` - Frontend UI (Port 2808)

---

## 📁 Project Structure

```
VEGA-SOL/
├── app/
│   ├── backend/               # FastAPI backend
│   │   ├── routes/           # API endpoints
│   │   ├── config/           # Configuration
│   │   ├── utils/            # Utilities
│   │   ├── DB/               # SQLite database
│   │   └── server.py         # Main server
│   └── frontend/             # React frontend
│       ├── src/
│       │   ├── components/   # UI components
│       │   ├── pages/        # Page components
│       │   ├── helpers/      # Helper modules
│       │   └── config/       # Configuration
│       └── public/           # Static assets
├── docker/                   # Docker configs
├── docker-compose.yml        # Docker orchestration
├── Dockerfile.backend        # Backend container
├── Dockerfile.frontend       # Frontend container
└── README.md                 # This file
```

---

## ⚙️ Configuration

### Environment Variables

**Backend (.env):**
```env
HOST=0.0.0.0
PORT=9991
DATABASE_PATH=./DB/vegaAIagent.db
```

**Frontend (.env):**
```env
REACT_APP_BACKEND_URL=http://localhost:9991
```

### Ports

| Service | Default Port | Docker Port |
|---------|--------------|-------------|
| Frontend | 3000 | 2808 |
| Backend | 9991 | 9991 |

---

## 🔧 Development

```bash
# Backend development
cd app/backend
python server.py  # Auto-reload enabled

# Frontend development
cd app/frontend
npm start  # Hot reload enabled
```

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

## 🙏 Acknowledgments

- OpenRouter for multi-model API access
- shadcn/ui for beautiful components
- FastAPI for the awesome Python framework
- All contributors and users

---

## 📧 Support

For issues and questions:
- Open an issue on GitHub
- Check the documentation in `/docs`
- Review Docker deployment guide in `DOCKER_DEPLOY.md`

---

**Made with ❤️ by VEGA SOL Team**

*Empowering developers with AI-powered code generation*
