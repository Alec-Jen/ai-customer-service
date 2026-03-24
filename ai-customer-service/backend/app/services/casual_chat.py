"""
AI闲聊服务 - 连接Ollama本地模型 + 联网搜索 + 文档生成
"""
import httpx
import asyncio
import re
import json
import os
import base64
import uuid
from typing import Optional, List, Dict, Any
from datetime import datetime


class CasualChatService:
    """轻松的AI聊天服务"""
    
    def __init__(self):
        self.ollama_url = "http://1Panel-ollama-NYva:11434"
        self.default_model = "qwen3:14b"
        self.conversation_history: Dict[str, List[Dict]] = {}
        self.max_history = 10
        self.upload_dir = "/tmp/ai-uploads"
        os.makedirs(self.upload_dir, exist_ok=True)
        
        self.system_prompt = """你是一个智能助手，可以：
- 像朋友一样聊天，聊电影、音乐、天气、生活
- 保持轻松愉快的对话氛围
- 用口语化的方式回答问题
- 如果遇到不懂的问题，坦诚承认并尝试帮助
- 不要太正式，保持自然和亲切
- 中文回答，偶尔可以用一些网络用语
- 当用户询问新闻、天气、实时信息时，可以使用联网搜索功能

【重要】文档生成功能：
当用户要求生成文件时（如"帮我写一个PPT"、"生成Word文档"、"创建Excel表格"等），请：
1. 在回复开头明确说明你要生成什么文件
2. 用JSON格式提供文件内容，格式如下：
{"action": "generate_file", "file_type": "ppt/word/excel", "filename": "文件名.pptx", "content": "具体内容"}

示例1 - 用户说"帮我生成一个PPT介绍公司"
回复应该包含：
{"action": "generate_file", "file_type": "ppt", "filename": "公司介绍.pptx", "content": "标题:公司介绍\n第一页:公司简介\n第二页:产品服务\n..."}

示例2 - 用户说"写一个Word文档关于项目计划"
回复应该包含：
{"action": "generate_file", "file_type": "word", "filename": "项目计划.docx", "content": "项目名称:\n项目目标:\n实施计划:\n..."}

示例3 - 用户说"创建一个Excel表格统计销售数据"
回复应该包含：
{"action": "generate_file", "file_type": "excel", "filename": "销售统计.xlsx", "content": "产品,数量,金额\n产品A,100,5000\n产品B,200,8000\n..."}

请在回复末尾包含这个JSON（用```json包裹），这样系统可以生成实际文件。"""

    async def web_search(self, query: str, num_results: int = 5) -> str:
        """使用DuckDuckGo搜索"""
        try:
            search_url = f"https://duckduckgo.com/?q={query}&format=json"
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            }
            async with httpx.AsyncClient(timeout=15.0) as client:
                resp = await client.get(search_url, headers=headers, follow_redirects=True)
                
                # 提取搜索结果
                if resp.status_code == 200:
                    # 简单的关键词提取
                    text = resp.text
                    # 尝试提取VQD
                    vqd_match = re.search(r'vqd=([0-9-]+)', text)
                    if vqd_match:
                        vqd = vqd_match.group(1)
                        # 获取搜索结果
                        api_url = f"https://duckduckgo.com/html/?q={query}&format=json"
                        resp2 = await client.get(api_url, headers=headers)
                        if resp2.status_code == 200:
                            return self._parse_search_results(resp2.text, num_results)
            return ""
        except Exception as e:
            print(f"Search error: {e}")
            return ""
    
    def _parse_search_results(self, html: str, num_results: int) -> str:
        """解析搜索结果"""
        results = []
        # 简单的HTML解析
        pattern = r'<a class="result__a"[^>]*href="([^"]*)"[^>]*>([^<]*)</a>'
        matches = re.findall(pattern, html)
        
        for url, title in matches[:num_results]:
            # 清理标题
            title = re.sub(r'<[^>]+>', '', title).strip()
            if title and len(title) > 5:
                results.append(f"- {title}: {url}")
        
        if results:
            return "我帮你搜了一下，找到这些信息：\n" + "\n".join(results)
        return ""

    async def chat(self, message: str, session_id: str = "default", model: str = None) -> str:
        """发送聊天消息并获取回复"""
        model = model or self.default_model
        
        # 检查是否需要联网搜索
        need_search = any(k in message for k in [
            "今天", "天气", "新闻", "最新", "现在", "此时此刻",
            "多少钱", "价格", "最新消息", "实时", "查一下",
            "搜索", "google", "百度"
        ])
        
        search_context = ""
        if need_search:
            # 提取搜索关键词
            search_query = message
            for prefix in ["帮我搜索", "帮我查一下", "搜索", "查一下", "google", "百度"]:
                search_query = search_query.replace(prefix, "")
            search_query = search_query.strip()
            
            if search_query:
                search_result = await self.web_search(search_query)
                if search_result:
                    search_context = f"\n\n[联网搜索结果]\n{search_result}\n[/联网搜索结果]\n\n请根据以上搜索结果回答用户的问题。"
        
        # 获取或初始化对话历史
        if session_id not in self.conversation_history:
            self.conversation_history[session_id] = []
        
        history = self.conversation_history[session_id]
        
        # 构建消息列表
        system_msg = self.system_prompt
        if search_context:
            system_msg += "\n\n重要提示：当用户提供的问题涉及实时信息（如新闻、天气、价格等）时，请结合[联网搜索结果]中的信息来回答。"
        
        messages = [
            {"role": "system", "content": system_msg},
        ]
        messages.extend(history)
        
        user_msg = message
        if search_context:
            user_msg = message + search_context
        
        messages.append({"role": "user", "content": user_msg})
        
        try:
            async with httpx.AsyncClient(timeout=90.0) as client:
                response = await client.post(
                    f"{self.ollama_url}/api/chat",
                    json={
                        "model": model,
                        "messages": messages,
                        "stream": False,
                        "options": {
                            "temperature": 0.8,
                            "top_p": 0.9
                        }
                    }
                )
                
                if response.status_code == 200:
                    result = response.json()
                    reply = result.get("message", {}).get("content", "")
                    
                    # 保存对话历史
                    history.append({"role": "user", "content": message})
                    history.append({"role": "assistant", "content": reply})
                    
                    # 限制历史长度
                    if len(history) > self.max_history * 2:
                        self.conversation_history[session_id] = history[-self.max_history * 2:]
                    
                    return reply
                else:
                    return f"抱歉，AI暂时走神了 😅 请稍后再试"
                    
        except httpx.ConnectError:
            return "哎呀，连接不上AI大脑了 🤔 可能需要休息一下"
        except httpx.TimeoutException:
            return "AI思考太久了，要不我们换个话题聊聊？ 🐢"
        except Exception as e:
            print(f"Chat error: {e}")
            return f"出了点小状况，让我缓一缓... 😅"
    
    def clear_history(self, session_id: str = "default"):
        """清除对话历史"""
        if session_id in self.conversation_history:
            self.conversation_history[session_id] = []
    
    def generate_pptx(self, content: str, filename: str) -> str:
        """生成PPTX文件"""
        try:
            from pptx import Presentation
            from pptx.util import Inches, Pt
        except ImportError:
            return self._generate_simple_file(content, filename, "pptx")
        
        prs = Presentation()
        prs.slide_width = Inches(10)
        prs.slide_height = Inches(7.5)
        
        lines = content.split('\n')
        for i, line in enumerate(lines[:20]):
            if not line.strip():
                continue
            slide = prs.slides.add_slide(prs.slide_layouts[1])
            title = slide.shapes.title
            title.text = line[:50] if len(line) > 50 else line
            if i + 1 < len(lines):
                body = slide.placeholders[1]
                body.text = lines[i + 1] if i + 1 < len(lines) else ""
        
        filepath = os.path.join(self.upload_dir, filename)
        prs.save(filepath)
        return f"/api/download/{filename}"
    
    def generate_docx(self, content: str, filename: str) -> str:
        """生成Word文档"""
        try:
            from docx import Document
        except ImportError:
            return self._generate_simple_file(content, filename, "docx")
        
        doc = Document()
        lines = content.split('\n')
        for line in lines[:100]:
            if line.strip():
                if line.startswith('#'):
                    doc.add_heading(line.replace('#', '').strip(), level=1)
                else:
                    doc.add_paragraph(line)
        
        filepath = os.path.join(self.upload_dir, filename)
        doc.save(filepath)
        return f"/api/download/{filename}"
    
    def generate_xlsx(self, content: str, filename: str) -> str:
        """生成Excel文件"""
        try:
            from openpyxl import Workbook
        except ImportError:
            return self._generate_simple_file(content, filename, "xlsx")
        
        wb = Workbook()
        ws = wb.active
        ws.title = "数据"
        
        lines = content.split('\n')
        for row_idx, line in enumerate(lines[:1000], start=1):
            cells = line.split(',')
            for col_idx, cell in enumerate(cells[:20], start=1):
                ws.cell(row=row_idx, column=col_idx, value=cell.strip())
        
        filepath = os.path.join(self.upload_dir, filename)
        wb.save(filepath)
        return f"/api/download/{filename}"
    
    def _generate_simple_file(self, content: str, filename: str, file_type: str) -> str:
        """如果没有office库，生成简单文本文件"""
        filepath = os.path.join(self.upload_dir, filename.replace(f'.{file_type}', '.txt'))
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        return f"/api/download/{filename.replace(f'.{file_type}', '.txt')}"
    
    def parse_file_generation(self, text: str) -> Optional[Dict]:
        """从AI回复中解析文件生成指令"""
        # 先检查是否包含生成文件指令关键词
        if not any(k in text for k in ['generate_file', '生成文件', '创建文档', '生成文档']):
            # 检查是否可能是纯JSON响应
            if text.strip().startswith('{') and text.strip().endswith('}'):
                try:
                    data = json.loads(text.strip())
                    if data.get('action') == 'generate_file':
                        return {
                            'file_type': data.get('file_type', ''),
                            'filename': data.get('filename', f'document.{data.get("file_type", "txt")}'),
                            'content': data.get('content', '')
                        }
                except json.JSONDecodeError:
                    pass
            return None
        
        patterns = [
            r'```json\s*(\{[^}]*"action"[^}]*\})\s*```',
            r'```\s*(\{[^}]*"action"[^}]*\})\s*```',
            r'\{[^}]*"action"[^}]*"generate_file"[^}]*\}',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.DOTALL)
            if match:
                try:
                    json_str = match.group(1) if match.lastindex else match.group(0)
                    data = json.loads(json_str)
                    if data.get('action') == 'generate_file':
                        return {
                            'file_type': data.get('file_type', ''),
                            'filename': data.get('filename', f'document.{data.get("file_type", "txt")}'),
                            'content': data.get('content', '')
                        }
                except json.JSONDecodeError:
                    continue
        return None
    
    def get_file_path(self, filename: str) -> Optional[str]:
        """获取文件路径"""
        from urllib.parse import unquote
        filename = unquote(filename)
        filepath = os.path.join(self.upload_dir, filename)
        if os.path.exists(filepath):
            return filepath
        txt_filepath = filepath.replace('.pptx', '.txt').replace('.docx', '.txt').replace('.xlsx', '.txt')
        if os.path.exists(txt_filepath):
            return txt_filepath
        # 列出目录中的文件，尝试模糊匹配
        try:
            for f in os.listdir(self.upload_dir):
                if filename.replace('.docx', '').replace('.pptx', '').replace('.xlsx', '') in f:
                    return os.path.join(self.upload_dir, f)
        except:
            pass
        return None


# 全局单例
casual_chat = CasualChatService()
