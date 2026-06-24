# 🌍 OpenWorld 开源世界

统一AI模型调用平台 - 一个接口，调用所有主流AI模型。

## 支持的模型

| 厂商 | 模型 | 价格 (input/output per 1M tokens) |
|------|------|-----------------------------------|
| OpenAI | GPT-5.4 | $2.50 / $15.00 |
| OpenAI | GPT-5.4 Mini | $0.75 / $4.50 |
| Anthropic | Claude Opus 4.8 | $5.00 / $25.00 |
| Anthropic | Claude Sonnet 4.6 | $3.00 / $15.00 |
| Google | Gemini 3.1 Pro | $2.00 / $12.00 |
| Google | Gemini 3 Flash | $0.50 / $3.00 |
| DeepSeek | V4 Pro | $0.435 / $0.87 |
| DeepSeek | V4 Flash | $0.14 / $0.28 |
| Alibaba | Qwen3 Max | $0.55 / $1.65 |

## 快速开始

### 1. 克隆项目

```bash
git clone https://github.com/your-username/openworld.git
cd openworld
```

### 2. 配置环境变量

```bash
cp .env.example .env
```

编辑 `.env` 文件，填入你的API Key。

### 3. 本地开发

**后端：**

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

**前端：**

```bash
cd frontend
npm install
npm run dev
```

访问 http://localhost:5173

### 4. 部署到 Vercel

```bash
# 安装 Vercel CLI
npm i -g vercel

# 部署
vercel

# 设置环境变量
vercel env add OPENAI_API_KEY
vercel env add ANTHROPIC_API_KEY
# ... 其他环境变量
```

## 项目结构

```
openworld/
├── backend/
│   ├── api/              # API端点
│   │   ├── chat.py       # 聊天接口
│   │   ├── stream.py     # 流式响应
│   │   ├── models.py     # 模型列表
│   │   └── compare.py    # 模型对比
│   ├── lib/
│   │   ├── providers/    # 厂商适配器
│   │   ├── config.py     # 配置管理
│   │   └── models.py     # 数据模型
│   ├── main.py           # FastAPI入口
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── views/        # 页面组件
│   │   ├── components/   # 公共组件
│   │   ├── api/          # API调用
│   │   └── stores/       # 状态管理
│   ├── package.json
│   └── vite.config.js
├── vercel.json           # Vercel配置
└── README.md
```

## API接口

### 获取模型列表

```bash
GET /api/models
```

### 聊天（非流式）

```bash
POST /api/chat
{
  "model": "gpt-5.4",
  "messages": [
    {"role": "user", "content": "Hello!"}
  ]
}
```

### 聊天（流式）

```bash
POST /api/stream
{
  "model": "gpt-5.4",
  "messages": [
    {"role": "user", "content": "Hello!"}
  ],
  "stream": true
}
```

### 模型对比

```bash
POST /api/compare
{
  "models": ["gpt-5.4", "claude-sonnet-4-6", "deepseek-v4-flash"],
  "messages": [
    {"role": "user", "content": "What is AI?"}
  ]
}
```

## License

MIT
