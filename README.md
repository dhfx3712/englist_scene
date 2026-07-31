# 场景化英语词汇学习工具

## 项目结构
```
codex_english/
├── backend/
│   ├── __init__.py
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   └── schemas.py
├── frontend/
│   └── index.html
├── init.sql
├── requirements.txt
└── README.md
```

## 启动步骤

1. **初始化数据库**
   ```bash
   sqlite3 scene_word.db < init.sql
   ```

2. **创建虚拟环境并安装依赖**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. **启动后端服务**
   ```bash
   uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
   ```

4. **打开前端页面**
   使用浏览器直接打开 `frontend/index.html`
