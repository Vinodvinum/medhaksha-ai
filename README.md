# 🏫 Medhaksha AI — Medhaksha Edu Hub

> A 16-week interactive course app for data analysts, data scientists, and AI/ML engineers. Built by Medhaksha Technology.

[![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Next.js](https://img.shields.io/badge/Next.js-000000?style=for-the-badge&logo=next.js&logoColor=white)](https://nextjs.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Medhaksha](https://img.shields.io/badge/Medhaksha-Technology-blueviolet?style=for-the-badge)](https://medhakshatech.in)

---

## 📋 Overview

**Medhaksha Edu Hub** is an AI-powered educational platform built for aspiring data analysts, data scientists, and AI/ML engineers. It provides a structured 16-week interactive curriculum, combining theoretical content with hands-on applied AI exercises.

Built and maintained by **Medhaksha Technology** — co-founded by Vinod M.

---

## ✨ Features

- 📚 16-week structured learning path for Data / AI / ML roles
- 🤖 AI-assisted learning and progress tracking
- 📊 Interactive quizzes, exercises, and assignments
- 📡 FastAPI backend for content and user management APIs
- 🌐 Next.js frontend with responsive UI
- 🗄️ PostgreSQL database for structured data storage
- 🔐 User authentication and progress persistence

---

## 🛠️ Tech Stack

| Layer | Tool | Purpose |
|-------|------|---------|
| Frontend | Next.js | Web application UI |
| Backend | FastAPI (Python) | REST API and business logic |
| Database | PostgreSQL | Structured data storage |
| AI | Python ML libs | AI-assisted features |
| Deployment | Vercel + Render | Frontend and backend hosting |

---

## 🏗️ Architecture

```
Browser
  ↓
Next.js Frontend (apps/web)
  ↓
FastAPI Backend (apps/api)
  ↓
PostgreSQL Database
```

---

## 📲 Setup & Run Locally

```bash
# Clone the repository
git clone https://github.com/Vinodvinum/medhaksha-ai.git
cd medhaksha-ai

# Backend setup
cd apps/api
pip install -r requirements.txt
uvicorn main:app --reload

# Frontend setup
cd apps/web
npm install
npm run dev
```

---

## 🏢 About Medhaksha Technology

**Medhaksha Technology** is an AI-focused edtech and product company co-founded by Vinod M, focused on making AI education accessible and practical.

🌐 [medhakshatech.in](https://medhakshatech.in)

---

## 👨‍💻 Author

**Vinod M** — AI Engineer | MCA Graduate | Co-founder, Medhaksha Technology

🌐 [vinod-ai.me](https://vinod-ai.me) · 💼 [LinkedIn](https://www.linkedin.com/in/vinod-m-b830061ba) · 📧 sanatanivinodmnayak@gmail.com

---

> Part of my applied AI portfolio — [vinod-ai.me](https://vinod-ai.me)
