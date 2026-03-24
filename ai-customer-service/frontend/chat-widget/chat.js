/**
 * AI智能客服对话窗口组件
 * 
 * 这是一个可嵌入网站的对话窗口组件，
 * 支持文字对话、消息气泡、报价卡片、订单卡片等功能
 * 
 * 使用方法：
 * 1. 引入 chat.css 和 chat.js
 * 2. 在页面中添加 <div id="ai-chat-widget"></div>
 * 3. 调用 AIClientChat.init({ apiUrl: '/api' })
 */

(function() {
    'use strict';

    // ========================================
    // 配置和常量
    // ========================================
    
    // 自动检测API地址 - 本地测试用IP:13000
    function getApiUrl() {
        const host = window.location.hostname;
        const port = window.location.port;
        if (host === 'localhost' || host === '127.0.0.1' || port === '13000') {
            return 'http://' + host + ':13000/api';
        }
        return '/api';
    }
    
    const DEFAULT_CONFIG = {
        apiUrl: getApiUrl(),                // API地址
        wsUrl: null,                        // WebSocket地址（可选）
        guestMessageLimit: 10,              // 游客消息限制
        theme: 'light',                     // 主题：light / dark
        position: 'right',                  // 位置：left / right
        bottom: '20px',                    // 距底部距离
        offsetX: '20px',                   // 水平偏移
        title: '在线客服',                  // 窗口标题
        welcomeMessage: '您好！很高兴为您服务，请问有什么可以帮您的？',
        uploadEnabled: true,                // 是否启用上传
        uploadTypes: ['jpg', 'jpeg', 'png', 'gif', 'pdf'],
        maxFileSize: 10 * 1024 * 1024     // 10MB
    };

    // ========================================
    // 工具函数
    // ========================================

    /**
     * 生成唯一ID
     */
    function generateId() {
        return 'msg_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
    }

    /**
     * 格式化时间
     */
    function formatTime(date) {
        const d = new Date(date);
        const hours = String(d.getHours()).padStart(2, '0');
        const minutes = String(d.getMinutes()).padStart(2, '0');
        return `${hours}:${minutes}`;
    }

    /**
     * 滚动到底部
     */
    function scrollToBottom(container) {
        requestAnimationFrame(() => {
            container.scrollTop = container.scrollHeight;
        });
    }

    /**
     * 防抖函数
     */
    function debounce(func, wait) {
        let timeout;
        return function(...args) {
            clearTimeout(timeout);
            timeout = setTimeout(() => func.apply(this, args), wait);
        };
    }

    // ========================================
    // AIClientChat 主类
    // ========================================

    class AIClientChat {
        constructor() {
            // 配置
            this.config = { ...DEFAULT_CONFIG };
            // 状态
            this.state = {
                isOpen: false,              // 窗口是否打开
                isLoading: false,           // 是否正在加载
                sessionId: null,             // 会话ID
                userId: null,               // 用户ID
                userInfo: null,             // 用户信息
                isLoggedIn: false,          // 是否已登录
                messageCount: 0,            // 消息计数
                needRegister: false,        // 是否需要注册
                messages: []                // 消息列表
            };
            // DOM元素
            this.elements = {};
        }

        /**
         * 初始化对话窗口
         * @param {Object} config - 配置参数
         */
        init(config = {}) {
            // 合并配置
            this.config = { ...DEFAULT_CONFIG, ...config };
            
            // 创建DOM结构
            this._createWidget();
            
            // 绑定事件
            this._bindEvents();
            
            // 加载用户状态
            this._loadUserState();
            
            console.log('AI客服对话窗口已初始化');
        }

        /**
         * 创建Widget DOM结构
         * @private
         */
        _createWidget() {
            const container = document.getElementById('ai-chat-widget') || document.body;
            
            // 创建主容器
            const widget = document.createElement('div');
            widget.id = 'ai-chat-widget';
            widget.className = `ai-chat-widget ${this.config.position}`;
            
            // 设置样式
            widget.style.setProperty('--chat-bottom', this.config.bottom);
            widget.style.setProperty('--chat-offset', this.config.offsetX);
            
            widget.innerHTML = `
                <!-- 悬浮按钮 -->
                <div class="chat-launcher" id="chatLauncher">
                    <div class="chat-icon">
                        <svg viewBox="0 0 24 24" width="24" height="24">
                            <path fill="currentColor" d="M20 2H4c-1.1 0-2 .9-2 2v18l4-4h14c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2zm0 14H6l-2 2V4h16v12z"/>
                        </svg>
                    </div>
                    <div class="chat-badge" id="chatBadge" style="display:none">0</div>
                </div>
                
                <!-- 对话窗口 -->
                <div class="chat-window" id="chatWindow">
                    <!-- 头部 -->
                    <div class="chat-header">
                        <div class="chat-header-info">
                            <div class="chat-avatar">
                                <svg viewBox="0 0 24 24" width="20" height="20">
                                    <path fill="currentColor" d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-1 17.93c-3.95-.49-7-3.85-7-7.93 0-.62.08-1.21.21-1.79L9 15v1c0 1.1.9 2 2 2v1.93zm6.9-2.54c-.26-.81-1-1.39-1.9-1.39h-1v-3c0-.55-.45-1-1-1H8v-2h2c.55 0 1-.45 1-1V7h2c1.1 0 2-.9 2-2v-.41c2.93 1.19 5 4.06 5 7.41 0 2.08-.8 3.97-2.1 5.39z"/>
                                </svg>
                            </div>
                            <div class="chat-header-text">
                                <div class="chat-title">${this.config.title}</div>
                                <div class="chat-status">
                                    <span class="status-dot"></span>
                                    <span class="status-text">在线</span>
                                </div>
                            </div>
                        </div>
                        <button class="chat-close-btn" id="chatCloseBtn">
                            <svg viewBox="0 0 24 24" width="20" height="20">
                                <path fill="currentColor" d="M19 6.41L17.59 5 12 10.59 6.41 5 5 6.41 10.59 12 5 17.59 6.41 19 12 13.41 17.59 19 19 17.59 13.41 12z"/>
                            </svg>
                        </button>
                    </div>
                    
                    <!-- 消息区域 -->
                    <div class="chat-messages" id="chatMessages">
                        <!-- 欢迎消息会通过JS添加 -->
                    </div>
                    
                    <!-- 登录提示 -->
                    <div class="chat-login-tip" id="chatLoginTip" style="display:none">
                        <div class="login-tip-content">
                            <p>继续对话需要先登录/注册</p>
                            <button class="btn-primary" id="openLoginBtn">去登录</button>
                        </div>
                    </div>
                    
                    <!-- 输入区域 -->
                    <div class="chat-input-area" id="chatInputArea">
                        <!-- 文件预览 -->
                        <div class="chat-file-preview" id="chatFilePreview" style="display:none"></div>
                        
                        <!-- 输入框 -->
                        <div class="chat-input-wrapper">
                            ${this.config.uploadEnabled ? `
                            <button class="chat-upload-btn" id="chatUploadBtn" title="上传图片">
                                <svg viewBox="0 0 24 24" width="20" height="20">
                                    <path fill="currentColor" d="M21.41 11.58l-9-9C12.05 2.22 11.55 2 11 2H4c-1.1 0-2 .9-2 2v7c0 .55.22 1.05.59 1.42l9 9c.36.36.86.58 1.41.58.55 0 1.05-.22 1.41-.59l7-7c.37-.36.59-.86.59-1.41 0-.55-.23-1.06-.59-1.42zM5.5 7C4.67 7 4 6.33 4 5.5S4.67 4 5.5 4 7 4.67 7 5.5 6.33 7 5.5 7z"/>
                                </svg>
                            </button>
                            ` : ''}
                            <textarea 
                                class="chat-input" 
                                id="chatInput" 
                                placeholder="输入消息..."
                                rows="1"
                            ></textarea>
                            <button class="chat-send-btn" id="chatSendBtn">
                                <svg viewBox="0 0 24 24" width="20" height="20">
                                    <path fill="currentColor" d="M2.01 21L23 12 2.01 3 2 10l15 2-15 2z"/>
                                </svg>
                            </button>
                        </div>
                        <div class="chat-input-hint">
                            <span>按 Enter 发送，Shift+Enter 换行</span>
                        </div>
                    </div>
                    
                    <!-- 登录/注册弹窗 -->
                    <div class="chat-login-modal" id="chatLoginModal" style="display:none">
                        <div class="modal-content">
                            <div class="modal-header">
                                <h3>登录/注册</h3>
                                <button class="modal-close" id="modalCloseBtn">&times;</button>
                            </div>
                            <div class="modal-body">
                                <div class="form-group">
                                    <label>用户名</label>
                                    <input type="text" id="loginUsername" placeholder="请输入用户名">
                                </div>
                                <div class="form-group">
                                    <label>密码</label>
                                    <input type="password" id="loginPassword" placeholder="请输入密码">
                                </div>
                                <div class="form-actions">
                                    <button class="btn-secondary" id="switchToRegister">注册</button>
                                    <button class="btn-primary" id="doLoginBtn">登录</button>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            `;
            
            container.appendChild(widget);
            
            // 保存DOM引用
            this.elements = {
                widget,
                launcher: widget.querySelector('#chatLauncher'),
                window: widget.querySelector('#chatWindow'),
                messages: widget.querySelector('#chatMessages'),
                input: widget.querySelector('#chatInput'),
                sendBtn: widget.querySelector('#chatSendBtn'),
                uploadBtn: widget.querySelector('#chatUploadBtn'),
                loginTip: widget.querySelector('#chatLoginTip'),
                loginModal: widget.querySelector('#chatLoginModal'),
                badge: widget.querySelector('#chatBadge')
            };
        }

        /**
         * 绑定事件
         * @private
         */
        _bindEvents() {
            const { launcher, window, sendBtn, input, loginTip, loginModal } = this.elements;
            
            // 打开/关闭窗口
            launcher.addEventListener('click', () => this.toggle());
            
            // 关闭按钮
            this.elements.closeBtn = window.querySelector('#chatCloseBtn');
            this.elements.closeBtn?.addEventListener('click', () => this.close());
            
            // 发送按钮
            sendBtn.addEventListener('click', () => this.sendMessage());
            
            // 输入框事件
            input.addEventListener('keydown', (e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    this.sendMessage();
                }
            });
            
            // 自动调整输入框高度
            input.addEventListener('input', () => {
                input.style.height = 'auto';
                input.style.height = Math.min(input.scrollHeight, 120) + 'px';
            });
            
            // 登录提示
            const openLoginBtn = loginTip.querySelector('#openLoginBtn');
            openLoginBtn?.addEventListener('click', () => this.showLoginModal());
            
            // 登录弹窗
            const modalCloseBtn = loginModal.querySelector('#modalCloseBtn');
            modalCloseBtn?.addEventListener('click', () => this.hideLoginModal());
            
            const doLoginBtn = loginModal.querySelector('#doLoginBtn');
            doLoginBtn?.addEventListener('click', () => this.doLogin());
            
            const switchToRegister = loginModal.querySelector('#switchToRegister');
            switchToRegister?.addEventListener('click', () => this.doRegister());
            
            // 上传按钮
            if (this.elements.uploadBtn) {
                this.elements.uploadBtn.addEventListener('click', () => this.triggerUpload());
            }
        }

        /**
         * 加载用户状态
         * @private
         */
        async _loadUserState() {
            // 从localStorage读取用户信息
            const savedSession = localStorage.getItem('ai_chat_session');
            const savedUser = localStorage.getItem('ai_chat_user');
            
            if (savedSession) {
                try {
                    const session = JSON.parse(savedSession);
                    this.state.sessionId = session.sessionId;
                    this.state.userId = session.userId;
                    this.state.isLoggedIn = !!session.userId;
                    this.state.messageCount = session.messageCount || 0;
                } catch (e) {
                    console.error('加载会话失败:', e);
                }
            }
            
            if (savedUser) {
                try {
                    this.state.userInfo = JSON.parse(savedUser);
                } catch (e) {
                    console.error('加载用户信息失败:', e);
                }
            }
            
            // 如果没有sessionId，创建一个新的
            if (!this.state.sessionId) {
                this.state.sessionId = generateId();
                this._saveSession();
            }
            
            // 更新UI
            this._updateLoginUI();
        }

        /**
         * 保存会话状态
         * @private
         */
        _saveSession() {
            const session = {
                sessionId: this.state.sessionId,
                userId: this.state.userId,
                messageCount: this.state.messageCount
            };
            localStorage.setItem('ai_chat_session', JSON.stringify(session));
        }

        /**
         * 保存用户信息
         * @private
         */
        _saveUser() {
            if (this.state.userInfo) {
                localStorage.setItem('ai_chat_user', JSON.stringify(this.state.userInfo));
            } else {
                localStorage.removeItem('ai_chat_user');
            }
        }

        /**
         * 更新登录UI
         * @private
         */
        _updateLoginUI() {
            const { loginTip } = this.elements;
            
            if (this.state.isLoggedIn) {
                loginTip.style.display = 'none';
            } else if (this.state.messageCount >= this.config.guestMessageLimit) {
                loginTip.style.display = 'block';
            }
        }

        /**
         * 切换窗口
         */
        toggle() {
            this.state.isOpen ? this.close() : this.open();
        }

        /**
         * 打开窗口
         */
        open() {
            this.state.isOpen = true;
            this.elements.window.classList.add('open');
            this.elements.launcher.classList.add('hidden');
            
            // 如果是新会话，添加欢迎消息
            if (this.state.messages.length === 0) {
                this._addWelcomeMessage();
            }
            
            // 滚动到底部
            scrollToBottom(this.elements.messages);
            
            // 聚焦输入框
            this.elements.input?.focus();
        }

        /**
         * 关闭窗口
         */
        close() {
            this.state.isOpen = false;
            this.elements.window.classList.remove('open');
            this.elements.launcher.classList.remove('hidden');
        }

        /**
         * 添加欢迎消息
         * @private
         */
        _addWelcomeMessage() {
            this.addMessage({
                id: generateId(),
                type: 'ai',
                content: this.config.welcomeMessage,
                time: new Date().toISOString()
            });
        }

        /**
         * 添加消息到列表
         * @param {Object} message - 消息对象
         */
        addMessage(message) {
            const { messages } = this.elements;
            const msgEl = this._createMessageElement(message);
            messages.appendChild(msgEl);
            this.state.messages.push(message);
            scrollToBottom(messages);
        }

        /**
         * 创建消息元素
         * @param {Object} message - 消息对象
         * @returns {HTMLElement}
         * @private
         */
        _createMessageElement(message) {
            const div = document.createElement('div');
            div.className = `message message-${message.type}`;
            div.id = message.id;
            
            const time = formatTime(message.time || new Date());
            
            // 根据消息类型渲染不同内容
            if (message.type === 'ai' && message.replyType === 'quote') {
                // 报价卡片
                div.innerHTML = `
                    <div class="message-avatar ai-avatar">
                        <svg viewBox="0 0 24 24" width="16" height="16">
                            <path fill="currentColor" d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2z"/>
                        </svg>
                    </div>
                    <div class="message-content">
                        <div class="message-bubble quote-card">
                            <div class="quote-title">📦 商品报价</div>
                            <div class="quote-items">${this._formatQuoteItems(message.data?.items || [])}</div>
                            <div class="quote-footer">如有需要请告诉我</div>
                        </div>
                        <div class="message-text">${message.content}</div>
                        <div class="message-time">${time}</div>
                    </div>
                `;
            } else if (message.type === 'ai' && message.replyType === 'order') {
                // 订单卡片
                div.innerHTML = `
                    <div class="message-avatar ai-avatar">
                        <svg viewBox="0 0 24 24" width="16" height="16">
                            <path fill="currentColor" d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2z"/>
                        </svg>
                    </div>
                    <div class="message-content">
                        <div class="message-bubble order-card">
                            <div class="order-title">📋 订单确认</div>
                            <div class="order-items">${this._formatOrderItems(message.data?.items || [])}</div>
                            <div class="order-total">合计: ¥${message.data?.total || 0}</div>
                            <div class="order-footer">请确认您的联系方式和地址</div>
                        </div>
                        <div class="message-text">${message.content}</div>
                        <div class="message-time">${time}</div>
                    </div>
                `;
            } else if (message.type === 'ai' && message.replyType === 'service') {
                // 服务卡片
                div.innerHTML = `
                    <div class="message-avatar ai-avatar">
                        <svg viewBox="0 0 24 24" width="16" height="16">
                            <path fill="currentColor" d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2z"/>
                        </svg>
                    </div>
                    <div class="message-content">
                        <div class="message-bubble service-card">
                            <div class="service-title">🔧 服务项目</div>
                            <div class="service-items">${this._formatServiceItems(message.data?.items || [])}</div>
                        </div>
                        <div class="message-text">${message.content}</div>
                        <div class="message-time">${time}</div>
                    </div>
                `;
            } else if (message.type === 'image' && message.mediaUrl) {
                // 图片消息
                div.innerHTML = `
                    <div class="message-avatar ${message.type === 'user' ? '' : 'ai-avatar'}">
                        ${message.type === 'user' ? 'U' : 'AI'}
                    </div>
                    <div class="message-content">
                        <div class="message-bubble image-bubble">
                            <img src="${message.mediaUrl}" alt="图片" class="chat-image" onclick="AIClientChat.previewImage(this.src)">
                        </div>
                        <div class="message-time">${time}</div>
                    </div>
                `;
            } else {
                // 普通文本消息
                div.innerHTML = `
                    <div class="message-avatar ${message.type === 'user' ? '' : 'ai-avatar'}">
                        ${message.type === 'user' ? 'U' : 'AI'}
                    </div>
                    <div class="message-content">
                        <div class="message-bubble">${this._escapeHtml(message.content)}</div>
                        <div class="message-time">${time}</div>
                    </div>
                `;
            }
            
            return div;
        }

        /**
         * 格式化报价项
         * @private
         */
        _formatQuoteItems(items) {
            return items.map(item => `
                <div class="quote-item">
                    <div class="quote-item-name">${item.name}</div>
                    <div class="quote-item-price">¥${item.price}</div>
                    <div class="quote-item-unit">${item.unit || '个'}</div>
                </div>
            `).join('');
        }

        /**
         * 格式化订单项
         * @private
         */
        _formatOrderItems(items) {
            return items.map(item => `
                <div class="order-item">
                    <span class="order-item-name">${item.name}</span>
                    <span class="order-item-qty">x${item.quantity}</span>
                    <span class="order-item-price">¥${item.subtotal}</span>
                </div>
            `).join('');
        }

        /**
         * 格式化服务项
         * @private
         */
        _formatServiceItems(items) {
            return items.map(item => `
                <div class="service-item">
                    <div class="service-item-name">${item.name}</div>
                    <div class="service-item-price">¥${item.price}</div>
                    <div class="service-item-unit">${item.unit || '次'}</div>
                </div>
            `).join('');
        }

        /**
         * HTML转义
         * @private
         */
        _escapeHtml(text) {
            const div = document.createElement('div');
            div.textContent = text;
            return div.innerHTML;
        }

        /**
         * 发送消息
         */
        async sendMessage() {
            const { input } = this.elements;
            const content = input.value.trim();
            
            if (!content || this.state.isLoading) return;
            
            // 清空输入框
            input.value = '';
            input.style.height = 'auto';
            
            // 添加用户消息
            this.addMessage({
                id: generateId(),
                type: 'user',
                content: content,
                time: new Date().toISOString()
            });
            
            // 更新消息计数
            this.state.messageCount++;
            this._saveSession();
            
            // 检查是否需要登录
            if (!this.state.isLoggedIn && this.state.messageCount >= this.config.guestMessageLimit) {
                this._updateLoginUI();
            }
            
            // 显示加载状态
            this._showLoading();
            
            try {
                // 调用API
                const response = await this._callAPI('/chat/send', {
                    session_id: this.state.sessionId,
                    user_id: this.state.userId,
                    content: content,
                    content_type: 'text'
                });
                
                // 隐藏加载状态
                this._hideLoading();
                
                if (response.code === 200) {
                    // 添加AI回复
                    this.addMessage({
                        id: generateId(),
                        type: 'ai',
                        content: response.data.reply,
                        replyType: response.data.reply_type,
                        mediaUrl: response.data.reply_media,
                        data: response.data.data,
                        time: new Date().toISOString()
                    });
                    
                    // 检查是否需要注册
                    if (response.data.need_register && !this.state.isLoggedIn) {
                        this._updateLoginUI();
                    }
                } else {
                    this.addMessage({
                        id: generateId(),
                        type: 'ai',
                        content: '抱歉，出了点小问题，请稍后再试。',
                        time: new Date().toISOString()
                    });
                }
            } catch (error) {
                console.error('发送消息失败:', error);
                this._hideLoading();
                this.addMessage({
                    id: generateId(),
                    type: 'ai',
                    content: '网络好像有点问题，请稍后再试。',
                    time: new Date().toISOString()
                });
            }
        }

        /**
         * 调用API
         * @private
         */
        async _callAPI(endpoint, data) {
            const url = `${this.config.apiUrl}${endpoint}`;
            
            const response = await fetch(url, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(data)
            });
            
            return response.json();
        }

        /**
         * 显示加载状态
         * @private
         */
        _showLoading() {
            this.state.isLoading = true;
            this.elements.sendBtn.classList.add('loading');
            
            const loadingEl = document.createElement('div');
            loadingEl.className = 'message message-ai loading';
            loadingEl.id = 'loadingMessage';
            loadingEl.innerHTML = `
                <div class="message-avatar ai-avatar">
                    <svg viewBox="0 0 24 24" width="16" height="16">
                        <path fill="currentColor" d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2z"/>
                    </svg>
                </div>
                <div class="message-content">
                    <div class="message-bubble loading-bubble">
                        <span class="loading-dot"></span>
                        <span class="loading-dot"></span>
                        <span class="loading-dot"></span>
                    </div>
                </div>
            `;
            
            this.elements.messages.appendChild(loadingEl);
            scrollToBottom(this.elements.messages);
        }

        /**
         * 隐藏加载状态
         * @private
         */
        _hideLoading() {
            this.state.isLoading = false;
            this.elements.sendBtn.classList.remove('loading');
            
            const loadingEl = document.getElementById('loadingMessage');
            if (loadingEl) {
                loadingEl.remove();
            }
        }

        /**
         * 显示登录弹窗
         */
        showLoginModal() {
            this.elements.loginModal.style.display = 'flex';
        }

        /**
         * 隐藏登录弹窗
         */
        hideLoginModal() {
            this.elements.loginModal.style.display = 'none';
        }

        /**
         * 执行登录
         */
        async doLogin() {
            const username = document.getElementById('loginUsername').value.trim();
            const password = document.getElementById('loginPassword').value;
            
            if (!username || !password) {
                alert('请输入用户名和密码');
                return;
            }
            
            try {
                const response = await this._callAPI('/auth/login', {
                    username,
                    password
                });
                
                if (response.code === 200) {
                    this.state.isLoggedIn = true;
                    this.state.userId = response.data.user.id;
                    this.state.userInfo = response.data.user;
                    this.state.messageCount = 0;
                    
                    this._saveSession();
                    this._saveUser();
                    this._updateLoginUI();
                    this.hideLoginModal();
                    
                    this.addMessage({
                        id: generateId(),
                        type: 'ai',
                        content: '登录成功！请问有什么可以帮您的？',
                        time: new Date().toISOString()
                    });
                } else {
                    alert(response.msg || '登录失败');
                }
            } catch (error) {
                console.error('登录失败:', error);
                alert('登录失败，请稍后再试');
            }
        }

        /**
         * 执行注册
         */
        async doRegister() {
            const username = document.getElementById('loginUsername').value.trim();
            const password = document.getElementById('loginPassword').value;
            
            if (!username || !password) {
                alert('请输入用户名和密码');
                return;
            }
            
            if (password.length < 6) {
                alert('密码长度至少6位');
                return;
            }
            
            try {
                const response = await this._callAPI('/auth/register', {
                    username,
                    password
                });
                
                if (response.code === 200) {
                    // 注册成功后自动登录
                    await this.doLogin();
                } else {
                    alert(response.msg || '注册失败');
                }
            } catch (error) {
                console.error('注册失败:', error);
                alert('注册失败，请稍后再试');
            }
        }

        /**
         * 触发文件上传
         */
        triggerUpload() {
            const input = document.createElement('input');
            input.type = 'file';
            input.accept = this.config.uploadTypes.map(t => `.${t}`).join(',');
            input.onchange = (e) => this._handleFileUpload(e.target.files[0]);
            input.click();
        }

        /**
         * 处理文件上传
         * @private
         */
        async _handleFileUpload(file) {
            if (!file) return;
            
            // 检查文件大小
            if (file.size > this.config.maxFileSize) {
                alert('文件大小不能超过10MB');
                return;
            }
            
            // 检查文件类型
            const ext = file.name.split('.').pop().toLowerCase();
            if (!this.config.uploadTypes.includes(ext)) {
                alert('不支持的文件类型');
                return;
            }
            
            // 显示预览
            if (ext.match(/jpg|jpeg|png|gif/)) {
                const reader = new FileReader();
                reader.onload = (e) => {
                    this.addMessage({
                        id: generateId(),
                        type: 'user',
                        content: '[图片]',
                        contentType: 'image',
                        mediaUrl: e.target.result,
                        time: new Date().toISOString()
                    });
                };
                reader.readAsDataURL(file);
            } else {
                this.addMessage({
                    id: generateId(),
                    type: 'user',
                    content: `[文件] ${file.name}`,
                    time: new Date().toISOString()
                });
            }
            
            // 上传到服务器
            try {
                const formData = new FormData();
                formData.append('file', file);
                
                const response = await fetch(`${this.config.apiUrl}/chat/upload`, {
                    method: 'POST',
                    body: formData
                });
                
                const result = await response.json();
                if (result.code === 200) {
                    // 发送带图片的消息
                    await this._callAPI('/chat/send', {
                        session_id: this.state.sessionId,
                        user_id: this.state.userId,
                        content: '[图片消息]',
                        content_type: 'image',
                        media_url: result.data.url
                    });
                }
            } catch (error) {
                console.error('上传失败:', error);
            }
        }

        /**
         * 预览图片
         * @static
         */
        static previewImage(src) {
            const overlay = document.createElement('div');
            overlay.className = 'image-preview-overlay';
            overlay.innerHTML = `<img src="${src}" alt="预览">`;
            overlay.onclick = () => overlay.remove();
            document.body.appendChild(overlay);
        }
    }

    // 导出全局对象
    window.AIClientChat = new AIClientChat();

})();
