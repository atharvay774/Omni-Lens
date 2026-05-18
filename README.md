# 🧠 Multimodal AI Agent

<div align="center">

[![GitHub](https://img.shields.io/badge/GitHub-atharvay774-black?style=for-the-badge&logo=github)](https://github.com/atharvay774)
[![Email](https://img.shields.io/badge/Email-atharvay774%40gmail.com-red?style=for-the-badge&logo=gmail)](mailto:atharvay774@gmail.com)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.35%2B-FF4B4B?style=for-the-badge&logo=streamlit)](https://streamlit.io/)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)

</div>

---

## 📋 Table of Contents
- [Overview](#overview)
- [✨ Features](#-features)
- [🚀 Quick Start](#-quick-start)
- [📸 Screenshots](#-screenshots)
- [🔍 How It Works](#-how-it-works)
- [📁 Project Structure](#-project-structure)
- [🖼️ Supported Formats](#-supported-formats)
- [🛠️ Troubleshooting](#-troubleshooting)
- [👤 Author](#-author)
- [📄 License](#-license)

---

## Overview

A powerful **multimodal AI agent** with an intuitive web UI that analyzes any image and returns structured JSON output. Simply upload an image, ask a question, and watch the agent reason across both the visual and textual context to produce dynamic, intelligent responses.

Powered by **Llama 4 Scout** via the **Groq API** with a sleek **Streamlit** web interface for seamless interaction.

---

## ✨ Features

| Feature | Details |
|---------|---------|
| 🖼️ **Image Analysis** | Analyzes JPEG, PNG, WebP, and GIF formats |
| 💬 **Natural Language Processing** | Ask questions in plain English |
| 📊 **Structured JSON Output** | Dynamic schema based on image content |
| ⚡ **Lightning Fast** | Powered by Groq's high-speed inference API |
| 🎯 **No Predefined Categories** | Output adapts to what the image contains |
| 🔒 **Secure** | All processing respects your privacy |
| 🌐 **Web Interface** | Beautiful, responsive Streamlit UI |

---

## 🚀 Quick Start

### Prerequisites
- Python 3.10 or higher
- A free [Groq API Key](https://console.groq.com)

### Step 1️⃣: Clone & Setup

```bash
# Clone the repository
git clone https://github.com/atharvay774/multimodal-agent.git
cd multimodal-agent

# Create and activate virtual environment
python -m venv .venv

# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate
```

### Step 2️⃣: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3️⃣: Configure API Key

Create or update the `.env` file in the project root:

```env
GROQ_API_KEY=your_actual_groq_api_key_here
```

🎉 Get a **free** API key at [console.groq.com](https://console.groq.com) — **no credit card required!**

### Step 4️⃣: Run the Application

```bash
streamlit run app.py
```

🌐 Open your browser and navigate to **http://localhost:8501**

---

## 📸 Screenshots

### Dashboard Overview
![Dashboard Overview](assets/1.png)
*Main interface showing image upload and query input areas*

### Analysis Results
![Analysis Results](assets/2.png)
*Structured JSON output from multimodal analysis*

---

## 🔍 How It Works

The agent follows a simple yet powerful workflow:

```
┌─────────────────┐
│  Upload Image   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Ask a Question  │
└────────┬────────┘
         │
         ▼
┌──────────────────────────────┐
│ Agent Analyzes Image + Query  │
│ (Multimodal Reasoning)        │
└────────┬─────────────────────┘
         │
         ▼
┌─────────────────────────────┐
│ Generate Structured JSON    │
│ (Dynamic Schema)            │
└────────┬────────────────────┘
         │
         ▼
┌─────────────────┐
│ Return Results  │
└─────────────────┘
```

### Process Details:
1. 📤 **Upload** any image (receipts, whiteboards, screenshots, products, documents, etc.)
2. ❓ **Ask** a question in natural language
3. 🤖 **Agent** analyzes both the image and your question together
4. 📝 **Output** clean, structured JSON — no predefined categories
5. 🔄 **Adaptive** schema based on image content

---

## 📁 Project Structure

```
multimodal-agent/
│
├── 📄 .env                     # Configuration & API keys
├── 📄 .gitignore              # Git ignore rules
├── 📄 pyproject.toml          # Project metadata & dependencies
├── 📄 requirements.txt         # Pip dependency list
├── 📄 README.md               # This file
├── 📄 app.py                  # Streamlit web application
│
├── 📂 agent/
│   ├── __init__.py            # Package initialization
│   ├── client.py              # Groq API client (singleton)
│   ├── image.py               # Image loading & base64 encoding
│   ├── prompt.py              # System prompts & message assembly
│   ├── llm.py                 # LLM API calls & JSON parsing
│   └── agent.py               # High-level orchestrator
│
└── 📂 assets/
    ├── screenshot_1.png       # Dashboard overview
    └── screenshot_2.png       # Analysis results
```

---

## 🖼️ Supported Formats

| Format | Extension | Max Size | Notes |
|--------|-----------|----------|-------|
| **JPEG** | `.jpg`, `.jpeg` | 4 MB | Widely supported |
| **PNG** | `.png` | 4 MB | Best for clarity |
| **WebP** | `.webp` | 4 MB | Modern format |
| **GIF** | `.gif` | 4 MB | First frame analyzed |

> **Note:** Maximum file size is **4MB** (base64 encoded). Larger images need compression.



---

## 👤 Author

<div align="center">

**Atharva Y**

[![GitHub](https://img.shields.io/badge/GitHub-atharvay774-black?style=flat-square&logo=github)](https://github.com/atharvay774)
[![Email](https://img.shields.io/badge/Email-atharvay774%40gmail.com-red?style=flat-square&logo=gmail)](mailto:atharvay774@gmail.com)

</div>

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

### MIT License Summary:
- ✅ **Allowed:** Commercial use, modification, distribution, private use
- ⚠️ **Required:** License and copyright notice
- ❌ **Not allowed:** Liability or warranty

---

<div align="center">

### 🌟 If you found this project helpful, please consider giving it a star! ⭐

Made with ❤️ by [Atharva Y](https://github.com/atharvay774)

</div>
