// AI智能客服平台 - 管理后台主JS

$(document).ready(function() {
    // 侧边栏切换
    $('#menu-toggle').click(function(e) {
        e.preventDefault();
        $('#wrapper').toggleClass('toggled');
    });
    
    // 导航点击
    $('.sidebar .list-group-item').click(function(e) {
        e.preventDefault();
        const page = $(this).data('page');
        
        $('.sidebar .list-group-item').removeClass('active');
        $(this).addClass('active');
        
        loadPage(page);
        
        // 更新URL hash
        window.location.hash = page;
    });
    
    // 根据hash加载页面
    if (window.location.hash) {
        const page = window.location.hash.substring(1);
        loadPage(page);
    } else {
        loadPage('dashboard');
    }
    
    // 退出登录
    $('#btn-logout').click(function() {
        localStorage.removeItem('admin_token');
        localStorage.removeItem('admin_user');
        window.location.href = 'login.html';
    });
    
    // 检查登录状态
    checkLogin();
});

// 检查登录状态
function checkLogin() {
    const token = localStorage.getItem('admin_token');
    const user = localStorage.getItem('admin_user');
    
    if (!token) {
        window.location.href = 'login.html';
        return;
    }
    
    if (user) {
        try {
            const userData = JSON.parse(user);
            $('#current-user').text(userData.nickname || userData.username);
        } catch (e) {
            console.error('Parse user data error:', e);
        }
    }
}

// 加载页面
async function loadPage(page) {
    const $content = $('#page-content');
    $content.html('<div class="text-center py-5"><div class="loading"></div> 加载中...</div>');
    
    try {
        let html = '';
        
        switch(page) {
            case 'dashboard':
                html = await loadDashboard();
                break;
            case 'conversations':
                html = await loadConversations();
                break;
            case 'leads':
                html = await loadLeads();
                break;
            case 'orders':
                html = await loadOrders();
                break;
            case 'tickets':
                html = await loadTickets();
                break;
            case 'products':
                html = await loadProducts();
                break;
            case 'services':
                html = await loadServices();
                break;
            case 'knowledge':
                html = await loadKnowledge();
                break;
            case 'templates':
                html = await loadTemplates();
                break;
            case 'settings':
                html = await loadSettings();
                break;
            case 'admins':
                html = await loadAdmins();
                break;
            case 'roles':
                html = await loadRoles();
                break;
            default:
                html = '<div class="alert alert-info">页面开发中...</div>';
        }
        
        $content.html(html);
        
        // 初始化页面脚本
        initPageScripts(page);
        
    } catch (error) {
        console.error('Load page error:', error);
        $content.html('<div class="alert alert-danger">页面加载失败: ' + error.message + '</div>');
    }
}

// 初始化页面脚本
function initPageScripts(page) {
    switch(page) {
        case 'dashboard':
            loadDashboardStats();
            break;
        case 'leads':
            initLeadsPage();
            break;
        case 'orders':
            initOrdersPage();
            break;
        case 'tickets':
            initTicketsPage();
            break;
        case 'products':
            initProductsPage();
            break;
        case 'services':
            initServicesPage();
            break;
        case 'knowledge':
            initKnowledgePage();
            break;
        case 'conversations':
            initConversationsPage();
            break;
        case 'admins':
            initAdminsPage();
            break;
        case 'roles':
            initRolesPage();
            break;
    }
}

// 页面HTML模板

// 数据看板
async function loadDashboard() {
    return `
        <h4 class="page-title"><i class="fas fa-tachometer-alt mr-2"></i>数据看板</h4>
        
        <div class="row mb-4" id="stats-cards">
            <div class="col-md-3">
                <div class="card stat-card">
                    <div class="card-body d-flex align-items-center">
                        <div class="icon bg-primary text-white mr-3">
                            <i class="fas fa-comments"></i>
                        </div>
                        <div>
                            <div class="stat-value" id="stat-conversations">-</div>
                            <div class="stat-label">对话总数</div>
                        </div>
                    </div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card stat-card">
                    <div class="card-body d-flex align-items-center">
                        <div class="icon bg-success text-white mr-3">
                            <i class="fas fa-handshake"></i>
                        </div>
                        <div>
                            <div class="stat-value" id="stat-leads">-</div>
                            <div class="stat-label">商机总数</div>
                        </div>
                    </div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card stat-card">
                    <div class="card-body d-flex align-items-center">
                        <div class="icon bg-warning text-white mr-3">
                            <i class="fas fa-shopping-cart"></i>
                        </div>
                        <div>
                            <div class="stat-value" id="stat-orders">-</div>
                            <div class="stat-label">订单总数</div>
                        </div>
                    </div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card stat-card">
                    <div class="card-body d-flex align-items-center">
                        <div class="icon bg-info text-white mr-3">
                            <i class="fas fa-ticket-alt"></i>
                        </div>
                        <div>
                            <div class="stat-value" id="stat-tickets">-</div>
                            <div class="stat-label">工单总数</div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
        
        <div class="row mb-4">
            <div class="col-md-8">
                <div class="card">
                    <div class="card-header">
                        <h5 class="mb-0"><i class="fas fa-chart-line mr-2"></i>数据趋势</h5>
                    </div>
                    <div class="card-body">
                        <canvas id="trendChart" height="100"></canvas>
                    </div>
                </div>
            </div>
            <div class="col-md-4">
                <div class="card">
                    <div class="card-header">
                        <h5 class="mb-0"><i class="fas fa-chart-pie mr-2"></i>工单状态分布</h5>
                    </div>
                    <div class="card-body">
                        <canvas id="ticketChart"></canvas>
                    </div>
                </div>
            </div>
        </div>
        
        <div class="row">
            <div class="col-md-6">
                <div class="card">
                    <div class="card-header d-flex justify-content-between align-items-center">
                        <h5 class="mb-0">最新商机</h5>
                        <a href="#leads" class="btn btn-sm btn-outline-primary" onclick="navigateTo('leads')">查看全部</a>
                    </div>
                    <div class="card-body p-0">
                        <div class="table-responsive">
                            <table class="table table-hover mb-0">
                                <thead>
                                    <tr>
                                        <th>编号</th>
                                        <th>类型</th>
                                        <th>客户</th>
                                        <th>状态</th>
                                    </tr>
                                </thead>
                                <tbody id="recent-leads">
                                    <tr><td colspan="4" class="text-center text-muted">加载中...</td></tr>
                                </tbody>
                            </table>
                        </div>
                    </div>
                </div>
            </div>
            <div class="col-md-6">
                <div class="card">
                    <div class="card-header d-flex justify-content-between align-items-center">
                        <h5 class="mb-0">快捷操作</h5>
                    </div>
                    <div class="card-body">
                        <div class="row text-center">
                            <div class="col-4 mb-3">
                                <a href="#products" onclick="navigateTo('products')" class="text-decoration-none">
                                    <div class="p-3 border rounded">
                                        <i class="fas fa-box fa-2x text-primary mb-2"></i>
                                        <div class="small">商品管理</div>
                                    </div>
                                </a>
                            </div>
                            <div class="col-4 mb-3">
                                <a href="#knowledge" onclick="navigateTo('knowledge')" class="text-decoration-none">
                                    <div class="p-3 border rounded">
                                        <i class="fas fa-book fa-2x text-info mb-2"></i>
                                        <div class="small">知识库</div>
                                    </div>
                                </a>
                            </div>
                            <div class="col-4 mb-3">
                                <a href="#tickets" onclick="navigateTo('tickets')" class="text-decoration-none">
                                    <div class="p-3 border rounded">
                                        <i class="fas fa-ticket-alt fa-2x text-warning mb-2"></i>
                                        <div class="small">工单管理</div>
                                    </div>
                                </a>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    `;
}

// 加载统计数据
let trendChart = null;
let ticketChart = null;

async function loadDashboardStats() {
    // 整体统计
    try {
        const statsResponse = await api.get('/admin/stats');
        if (statsResponse.code === 200) {
            const data = statsResponse.data;
            $('#stat-conversations').text(data?.conversations?.total || 0);
            $('#stat-leads').text(data?.leads?.total || 0);
            $('#stat-orders').text(data?.orders?.total || 0);
            $('#stat-tickets').text(data?.tickets?.total || 0);
            
            // 渲染图表
            renderTrendChart(data);
            renderTicketChart(data);
        }
    } catch (e) {
        console.error('Failed to load stats:', e);
    }
    
    // 最新商机
    try {
        const recentLeads = await api.get('/leads', { page: 1, page_size: 5 });
        if (recentLeads.code === 200 && recentLeads.data?.list && recentLeads.data.list.length > 0) {
            let html = '';
            recentLeads.data.list.forEach(lead => {
                const statusNames = {new:'新线索',contacted:'已联系',qualified:'Qualified',proposal:'方案已发',negotiating:'谈判中',won:'已成交',lost:'已流失'};
                const statusClass = {new:'primary',contacted:'info',qualified:'info',proposal:'warning',negotiating:'warning',won:'success',lost:'secondary'};
                html += `
                    <tr>
                        <td>${lead.lead_no}</td>
                        <td>${lead.intent_type_name || lead.intent_type}</td>
                        <td>${lead.customer_name || '-'}</td>
                        <td><span class="badge badge-${statusClass[lead.status] || 'secondary'}">${statusNames[lead.status] || lead.status}</span></td>
                    </tr>
                `;
            });
            $('#recent-leads').html(html);
        } else {
            $('#recent-leads').html('<tr><td colspan="4" class="text-center text-muted">暂无商机数据</td></tr>');
        }
    } catch (e) {
        console.error('Failed to load recent leads:', e);
        $('#recent-leads').html('<tr><td colspan="4" class="text-center text-muted">加载失败</td></tr>');
    }
}

function renderTrendChart(data) {
    const ctx = document.getElementById('trendChart');
    if (!ctx) return;
    
    if (trendChart) trendChart.destroy();
    
    const convTotal = data?.conversations?.total || 0;
    const leadsTotal = data?.leads?.total || 0;
    const ordersTotal = data?.orders?.total || 0;
    const ticketsTotal = data?.tickets?.total || 0;
    
    trendChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['对话', '商机', '订单', '工单'],
            datasets: [{
                label: '总数',
                data: [convTotal, leadsTotal, ordersTotal, ticketsTotal],
                backgroundColor: [
                    'rgba(102, 126, 234, 0.8)',
                    'rgba(40, 167, 69, 0.8)',
                    'rgba(255, 193, 7, 0.8)',
                    'rgba(23, 162, 184, 0.8)'
                ],
                borderRadius: 6
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: { display: false }
            },
            scales: {
                y: { beginAtZero: true, ticks: { stepSize: 1 } }
            }
        }
    });
}

function renderTicketChart(data) {
    const ctx = document.getElementById('ticketChart');
    if (!ctx) return;
    
    if (ticketChart) ticketChart.destroy();
    
    const byStatus = data?.tickets?.by_status || {};
    const labels = [];
    const values = [];
    const colors = [];
    
    const statusMap = {
        'pending': { name: '待处理', color: '#ffc107' },
        'processing': { name: '处理中', color: '#17a2b8' },
        'resolved': { name: '已解决', color: '#28a745' },
        'closed': { name: '已关闭', color: '#6c757d' }
    };
    
    Object.entries(statusMap).forEach(([key, val]) => {
        labels.push(val.name);
        values.push(byStatus[key] || 0);
        colors.push(val.color);
    });
    
    if (values.every(v => v === 0)) {
        labels = ['暂无数据'];
        values = [1];
        colors = ['#e9ecef'];
    }
    
    ticketChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                data: values,
                backgroundColor: colors,
                borderWidth: 0
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    position: 'bottom'
                }
            }
        }
    });
}

// 商机管理页面
async function loadLeads() {
    return `
        <h4 class="page-title"><i class="fas fa-handshake mr-2"></i>商机管理</h4>
        
        <div class="card">
            <div class="card-header d-flex justify-content-between align-items-center">
                <div class="d-flex">
                    <input type="text" class="form-control mr-2" id="lead-search" placeholder="搜索商机..." style="width: 200px;">
                    <select class="form-control mr-2" id="lead-status" style="width: 120px;">
                        <option value="">全部状态</option>
                        <option value="new">新建</option>
                        <option value="contacted">已联系</option>
                        <option value="qualified">qualified</option>
                        <option value="converted">已转化</option>
                        <option value="lost">已流失</option>
                    </select>
                    <button class="btn btn-primary" id="btn-search-lead">
                        <i class="fas fa-search mr-1"></i>搜索
                    </button>
                </div>
                <button class="btn btn-success" id="btn-export-lead">
                    <i class="fas fa-download mr-1"></i>导出
                </button>
            </div>
            <div class="card-body p-0">
                <div class="table-responsive">
                    <table class="table table-hover mb-0">
                        <thead>
                            <tr>
                                <th><input type="checkbox" id="check-all-leads"></th>
                                <th>编号</th>
                                <th>类型</th>
                                <th>客户</th>
                                <th>联系方式</th>
                                <th>需求</th>
                                <th>状态</th>
                                <th>来源</th>
                                <th>时间</th>
                                <th>操作</th>
                            </tr>
                        </thead>
                        <tbody id="leads-table-body">
                            <tr><td colspan="10" class="text-center py-4">加载中...</td></tr>
                        </tbody>
                    </table>
                </div>
            </div>
            <div class="card-footer">
                <div class="d-flex justify-content-between align-items-center">
                    <div>
                        <button class="btn btn-sm btn-outline-primary" id="btn-batch-assign">
                            <i class="fas fa-user-plus mr-1"></i>批量分配
                        </button>
                    </div>
                    <nav>
                        <ul class="pagination mb-0" id="leads-pagination">
                        </ul>
                    </nav>
                </div>
            </div>
        </div>
    `;
}

// 对话记录页面
async function loadConversations() {
    return `
        <h4 class="page-title"><i class="fas fa-comments mr-2"></i>对话记录</h4>
        
        <div class="card">
            <div class="card-header">
                <div class="row">
                    <div class="col-md-4">
                        <input type="text" class="form-control" id="conv-search" placeholder="搜索会话ID或内容...">
                    </div>
                    <div class="col-md-3">
                        <input type="date" class="form-control" id="conv-start-date">
                    </div>
                    <div class="col-md-3">
                        <input type="date" class="form-control" id="conv-end-date">
                    </div>
                    <div class="col-md-2">
                        <button class="btn btn-primary btn-block" id="btn-search-conv">
                            <i class="fas fa-search mr-1"></i>搜索
                        </button>
                    </div>
                </div>
            </div>
            <div class="card-body p-0">
                <div class="table-responsive">
                    <table class="table table-hover mb-0">
                        <thead>
                            <tr>
                                <th>会话ID</th>
                                <th>用户</th>
                                <th>消息数</th>
                                <th>状态</th>
                                <th>创建时间</th>
                                <th>最后消息</th>
                                <th>操作</th>
                            </tr>
                        </thead>
                        <tbody id="conversations-table-body">
                            <tr><td colspan="7" class="text-center py-4">加载中...</td></tr>
                        </tbody>
                    </table>
                </div>
            </div>
            <div class="card-footer">
                <nav>
                    <ul class="pagination mb-0 justify-content-center" id="conversations-pagination">
                    </ul>
                </nav>
            </div>
        </div>
    `;
}

// 订单管理页面
async function loadOrders() {
    return `
        <h4 class="page-title"><i class="fas fa-shopping-cart mr-2"></i>订单管理</h4>
        
        <div class="card">
            <div class="card-header">
                <div class="d-flex justify-content-between align-items-center">
                    <div class="d-flex">
                        <input type="text" class="form-control mr-2" id="order-search" placeholder="订单号/客户..." style="width: 200px;">
                        <select class="form-control mr-2" id="order-status" style="width: 120px;">
                            <option value="">全部状态</option>
                            <option value="pending">待确认</option>
                            <option value="confirmed">已确认</option>
                            <option value="processing">处理中</option>
                            <option value="completed">已完成</option>
                            <option value="cancelled">已取消</option>
                        </select>
                        <button class="btn btn-primary" id="btn-search-order">
                            <i class="fas fa-search mr-1"></i>搜索
                        </button>
                    </div>
                    <button class="btn btn-success" id="btn-export-order">
                        <i class="fas fa-download mr-1"></i>导出
                    </button>
                </div>
            </div>
            <div class="card-body p-0">
                <div class="table-responsive">
                    <table class="table table-hover mb-0">
                        <thead>
                            <tr>
                                <th>订单号</th>
                                <th>类型</th>
                                <th>客户</th>
                                <th>联系方式</th>
                                <th>商品数</th>
                                <th>金额</th>
                                <th>状态</th>
                                <th>时间</th>
                                <th>操作</th>
                            </tr>
                        </thead>
                        <tbody id="orders-table-body">
                            <tr><td colspan="9" class="text-center py-4">加载中...</td></tr>
                        </tbody>
                    </table>
                </div>
            </div>
            <div class="card-footer">
                <nav>
                    <ul class="pagination mb-0 justify-content-center" id="orders-pagination">
                    </ul>
                </nav>
            </div>
        </div>
    `;
}

// 工单管理页面
async function loadTickets() {
    return `
        <h4 class="page-title"><i class="fas fa-ticket-alt mr-2"></i>工单管理</h4>
        
        <div class="card">
            <div class="card-header">
                <div class="d-flex justify-content-between align-items-center">
                    <div class="d-flex">
                        <input type="text" class="form-control mr-2" id="ticket-search" placeholder="工单号/标题..." style="width: 200px;">
                        <select class="form-control mr-2" id="ticket-type" style="width: 130px;">
                            <option value="">全部类型</option>
                            <option value="price_approval">价格审批</option>
                            <option value="transfer">转人工</option>
                            <option value="external_quote">外部询价</option>
                            <option value="custom">其他</option>
                        </select>
                        <select class="form-control mr-2" id="ticket-status" style="width: 120px;">
                            <option value="">全部状态</option>
                            <option value="pending">待处理</option>
                            <option value="processing">处理中</option>
                            <option value="resolved">已解决</option>
                            <option value="closed">已关闭</option>
                        </select>
                        <select class="form-control mr-2" id="ticket-priority" style="width: 100px;">
                            <option value="">优先级</option>
                            <option value="low">低</option>
                            <option value="medium">中</option>
                            <option value="high">高</option>
                            <option value="urgent">紧急</option>
                        </select>
                        <button class="btn btn-primary" id="btn-search-ticket">
                            <i class="fas fa-search mr-1"></i>搜索
                        </button>
                    </div>
                </div>
            </div>
            <div class="card-body p-0">
                <div class="table-responsive">
                    <table class="table table-hover mb-0">
                        <thead>
                            <tr>
                                <th>工单号</th>
                                <th>类型</th>
                                <th>标题</th>
                                <th>优先级</th>
                                <th>状态</th>
                                <th>处理人</th>
                                <th>创建时间</th>
                                <th>操作</th>
                            </tr>
                        </thead>
                        <tbody id="tickets-table-body">
                            <tr><td colspan="8" class="text-center py-4">加载中...</td></tr>
                        </tbody>
                    </table>
                </div>
            </div>
            <div class="card-footer">
                <nav>
                    <ul class="pagination mb-0 justify-content-center" id="tickets-pagination">
                    </ul>
                </nav>
            </div>
        </div>
    `;
}

// 商品管理页面
async function loadProducts() {
    return `
        <h4 class="page-title"><i class="fas fa-box mr-2"></i>商品管理</h4>
        
        <div class="card">
            <div class="card-header d-flex justify-content-between">
                <div class="d-flex">
                    <input type="text" class="form-control mr-2" id="product-search" placeholder="商品名称/SKU..." style="width: 200px;">
                    <select class="form-control mr-2" id="product-category" style="width: 130px;">
                        <option value="">全部分类</option>
                    </select>
                    <button class="btn btn-primary" id="btn-search-product">
                        <i class="fas fa-search mr-1"></i>搜索
                    </button>
                </div>
                <div>
                    <button class="btn btn-success mr-2" id="btn-add-product">
                        <i class="fas fa-plus mr-1"></i>添加商品
                    </button>
                    <button class="btn btn-info mr-2" id="btn-import-product">
                        <i class="fas fa-upload mr-1"></i>导入
                    </button>
                    <button class="btn btn-outline-primary" id="btn-export-product">
                        <i class="fas fa-download mr-1"></i>导出
                    </button>
                </div>
            </div>
            <div class="card-body p-0">
                <div class="table-responsive">
                    <table class="table table-hover mb-0">
                        <thead>
                            <tr>
                                <th>SKU</th>
                                <th>商品名称</th>
                                <th>分类</th>
                                <th>品牌</th>
                                <th>单价</th>
                                <th>库存</th>
                                <th>状态</th>
                                <th>操作</th>
                            </tr>
                        </thead>
                        <tbody id="products-table-body">
                            <tr><td colspan="8" class="text-center py-4">加载中...</td></tr>
                        </tbody>
                    </table>
                </div>
            </div>
            <div class="card-footer">
                <nav>
                    <ul class="pagination mb-0 justify-content-center" id="products-pagination">
                    </ul>
                </nav>
            </div>
        </div>
    `;
}

// 服务管理页面
async function loadServices() {
    return `
        <h4 class="page-title"><i class="fas fa-cogs mr-2"></i>服务管理</h4>
        
        <div class="card">
            <div class="card-header d-flex justify-content-between">
                <div class="d-flex">
                    <input type="text" class="form-control mr-2" id="service-search" placeholder="服务名称/编码..." style="width: 200px;">
                    <button class="btn btn-primary" id="btn-search-service">
                        <i class="fas fa-search mr-1"></i>搜索
                    </button>
                </div>
                <div>
                    <button class="btn btn-success mr-2" id="btn-add-service">
                        <i class="fas fa-plus mr-1"></i>添加服务
                    </button>
                    <button class="btn btn-info" id="btn-import-service">
                        <i class="fas fa-upload mr-1"></i>导入
                    </button>
                </div>
            </div>
            <div class="card-body p-0">
                <div class="table-responsive">
                    <table class="table table-hover mb-0">
                        <thead>
                            <tr>
                                <th>编码</th>
                                <th>服务名称</th>
                                <th>分类</th>
                                <th>单价</th>
                                <th>单位</th>
                                <th>预计时长</th>
                                <th>操作</th>
                            </tr>
                        </thead>
                        <tbody id="services-table-body">
                            <tr><td colspan="7" class="text-center py-4">加载中...</td></tr>
                        </tbody>
                    </table>
                </div>
            </div>
            <div class="card-footer">
                <nav>
                    <ul class="pagination mb-0 justify-content-center" id="services-pagination">
                    </ul>
                </nav>
            </div>
        </div>
    `;
}

// 知识库页面
async function loadKnowledge() {
    return `
        <h4 class="page-title"><i class="fas fa-book mr-2"></i>知识库</h4>
        
        <div class="card">
            <div class="card-header d-flex justify-content-between">
                <div class="d-flex">
                    <input type="text" class="form-control mr-2" id="knowledge-search" placeholder="标题/关键词..." style="width: 200px;">
                    <select class="form-control mr-2" id="knowledge-type" style="width: 120px;">
                        <option value="">全部类型</option>
                        <option value="faq">FAQ</option>
                        <option value="article">文章</option>
                        <option value="guide">指南</option>
                    </select>
                    <button class="btn btn-primary" id="btn-search-knowledge">
                        <i class="fas fa-search mr-1"></i>搜索
                    </button>
                </div>
                <div>
                    <button class="btn btn-success mr-2" id="btn-add-knowledge">
                        <i class="fas fa-plus mr-1"></i>添加知识
                    </button>
                    <button class="btn btn-info" id="btn-import-knowledge">
                        <i class="fas fa-upload mr-1"></i>导入
                    </button>
                </div>
            </div>
            <div class="card-body p-0">
                <div class="table-responsive">
                    <table class="table table-hover mb-0">
                        <thead>
                            <tr>
                                <th>标题</th>
                                <th>类型</th>
                                <th>分类</th>
                                <th>关键词</th>
                                <th>浏览</th>
                                <th>操作</th>
                            </tr>
                        </thead>
                        <tbody id="knowledge-table-body">
                            <tr><td colspan="6" class="text-center py-4">加载中...</td></tr>
                        </tbody>
                    </table>
                </div>
            </div>
            <div class="card-footer">
                <nav>
                    <ul class="pagination mb-0 justify-content-center" id="knowledge-pagination">
                    </ul>
                </nav>
            </div>
        </div>
    `;
}

// 模板管理页面
async function loadTemplates() {
    return `
        <h4 class="page-title"><i class="fas fa-file-excel mr-2"></i>模板管理</h4>
        
        <div class="row">
            <div class="col-md-4">
                <div class="card">
                    <div class="card-header bg-primary text-white">
                        <h5 class="mb-0"><i class="fas fa-box mr-2"></i>商品模板</h5>
                    </div>
                    <div class="card-body text-center">
                        <i class="fas fa-file-csv fa-4x text-primary mb-3"></i>
                        <p class="text-muted">商品信息导入模板</p>
                        <button class="btn btn-primary mr-2" onclick="downloadTemplate('products')">
                            <i class="fas fa-download mr-1"></i>下载模板
                        </button>
                        <button class="btn btn-success" onclick="$('#import-product-file').click()">
                            <i class="fas fa-upload mr-1"></i>导入数据
                        </button>
                        <input type="file" id="import-product-file" accept=".csv" style="display:none" 
                               onchange="importProducts(this)">
                    </div>
                </div>
            </div>
            <div class="col-md-4">
                <div class="card">
                    <div class="card-header bg-success text-white">
                        <h5 class="mb-0"><i class="fas fa-cogs mr-2"></i>服务模板</h5>
                    </div>
                    <div class="card-body text-center">
                        <i class="fas fa-file-csv fa-4x text-success mb-3"></i>
                        <p class="text-muted">服务项目导入模板</p>
                        <button class="btn btn-success mr-2" onclick="downloadTemplate('services')">
                            <i class="fas fa-download mr-1"></i>下载模板
                        </button>
                        <button class="btn btn-info" onclick="$('#import-service-file').click()">
                            <i class="fas fa-upload mr-1"></i>导入数据
                        </button>
                        <input type="file" id="import-service-file" accept=".csv" style="display:none"
                               onchange="importServices(this)">
                    </div>
                </div>
            </div>
            <div class="col-md-4">
                <div class="card">
                    <div class="card-header bg-info text-white">
                        <h5 class="mb-0"><i class="fas fa-book mr-2"></i>知识库模板</h5>
                    </div>
                    <div class="card-body text-center">
                        <i class="fas fa-file-csv fa-4x text-info mb-3"></i>
                        <p class="text-muted">知识库内容导入模板</p>
                        <button class="btn btn-info mr-2" onclick="downloadTemplate('knowledge')">
                            <i class="fas fa-download mr-1"></i>下载模板
                        </button>
                        <button class="btn btn-warning" onclick="$('#import-knowledge-file').click()">
                            <i class="fas fa-upload mr-1"></i>导入数据
                        </button>
                        <input type="file" id="import-knowledge-file" accept=".csv" style="display:none"
                               onchange="importKnowledge(this)">
                    </div>
                </div>
            </div>
        </div>
        
        <div class="card mt-4">
            <div class="card-header">
                <h5 class="mb-0"><i class="fas fa-history mr-2"></i>导入记录</h5>
            </div>
            <div class="card-body p-0">
                <div class="table-responsive">
                    <table class="table table-hover mb-0">
                        <thead>
                            <tr>
                                <th>时间</th>
                                <th>类型</th>
                                <th>文件名</th>
                                <th>成功数</th>
                                <th>失败数</th>
                            </tr>
                        </thead>
                        <tbody id="import-history">
                            <tr><td colspan="5" class="text-center text-muted py-3">暂无导入记录</td></tr>
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    `;
}

// 系统设置页面
async function loadSettings() {
    return `
        <h4 class="page-title"><i class="fas fa-settings mr-2"></i>系统设置</h4>
        
        <div class="row">
            <div class="col-md-6">
                <div class="card">
                    <div class="card-header">
                        <h5 class="mb-0">通知设置</h5>
                    </div>
                    <div class="card-body">
                        <div class="form-group">
                            <label>企业微信Webhook</label>
                            <input type="text" class="form-control" id="wecom-webhook" placeholder="输入Webhook地址">
                        </div>
                        <div class="form-group">
                            <label>通知开关</label>
                            <div class="custom-control custom-switch">
                                <input type="checkbox" class="custom-control-input" id="notify-leads" checked>
                                <label class="custom-control-label" for="notify-leads">商机创建通知</label>
                            </div>
                            <div class="custom-control custom-switch">
                                <input type="checkbox" class="custom-control-input" id="notify-tickets" checked>
                                <label class="custom-control-label" for="notify-tickets">工单创建通知</label>
                            </div>
                        </div>
                        <button class="btn btn-primary" onclick="saveNotifySettings()">
                            <i class="fas fa-save mr-1"></i>保存设置
                        </button>
                    </div>
                </div>
            </div>
            <div class="col-md-6">
                <div class="card">
                    <div class="card-header">
                        <h5 class="mb-0">AI设置</h5>
                    </div>
                    <div class="card-body">
                        <div class="form-group">
                            <label>AI提供商</label>
                            <select class="form-control" id="ai-provider">
                                <option value="ollama">Ollama (本地)</option>
                                <option value="litellm">LiteLLM</option>
                                <option value="deepseek">DeepSeek</option>
                                <option value="qwen">通义千问</option>
                            </select>
                        </div>
                        <div class="form-group">
                            <label>AI模型</label>
                            <select class="form-control" id="ai-model">
                                <option value="qwen3:14b">Qwen3 14B</option>
                                <option value="llama3:8b">Llama3 8B</option>
                                <option value="deepseek-r1:14b">DeepSeek R1 14B</option>
                            </select>
                        </div>
                        <button class="btn btn-primary" onclick="saveAISettings()">
                            <i class="fas fa-save mr-1"></i>保存设置
                        </button>
                    </div>
                </div>
            </div>
        </div>
        
        <div class="card mt-4">
            <div class="card-header">
                <h5 class="mb-0">账号管理</h5>
            </div>
            <div class="card-body">
                <div class="row">
                    <div class="col-md-6">
                        <div class="form-group">
                            <label>当前账号</label>
                            <input type="text" class="form-control" value="admin" readonly>
                        </div>
                    </div>
                    <div class="col-md-6">
                        <div class="form-group">
                            <label>修改密码</label>
                            <input type="password" class="form-control" id="new-password" placeholder="输入新密码">
                        </div>
                    </div>
                </div>
                <button class="btn btn-warning" onclick="changePassword()">
                    <i class="fas fa-key mr-1"></i>修改密码
                </button>
            </div>
        </div>
    `;
}

// 初始化各页面脚本

// 商机页面初始化
function initLeadsPage() {
    loadLeadsData(1);
    
    $('#btn-search-lead').click(() => loadLeadsData(1));
    $('#lead-status').change(() => loadLeadsData(1));
    $('#lead-search').keypress(e => { if(e.which === 13) loadLeadsData(1); });
}

// 加载商机数据
async function loadLeadsData(page) {
    const keyword = $('#lead-search').val();
    const status = $('#lead-status').val();
    
    const params = { page, page_size: 15 };
    if (keyword) params.keyword = keyword;
    if (status) params.status = status;
    
    const response = await api.get('/leads', params);
    
    if (response.code === 200 && response.data) {
        renderLeadsTable(response.data.list);
        renderPagination('leads', response.data, loadLeadsData);
    } else {
        $('#leads-table-body').html('<tr><td colspan="10" class="text-center text-danger">加载失败</td></tr>');
    }
}

// 渲染商机表格
function renderLeadsTable(leads) {
    if (!leads || leads.length === 0) {
        $('#leads-table-body').html('<tr><td colspan="10" class="text-center text-muted">暂无数据</td></tr>');
        return;
    }
    
    let html = '';
    leads.forEach(lead => {
        html += `
            <tr>
                <td><input type="checkbox" class="lead-checkbox" value="${lead.id}"></td>
                <td>${lead.lead_no}</td>
                <td>${STATUS_MAP.intent_type[lead.intent_type] || lead.intent_type}</td>
                <td>${lead.customer_name || '-'}</td>
                <td>${lead.contact_phone || '-'}</td>
                <td title="${lead.demand}">${utils.truncate(lead.demand, 30)}</td>
                <td>${getStatusBadge('lead_status', lead.status)}</td>
                <td>${lead.source || 'web'}</td>
                <td>${utils.formatDate(lead.created_at)}</td>
                <td>
                    <button class="btn btn-sm btn-outline-primary" onclick="viewLead('${lead.id}')">
                        <i class="fas fa-eye"></i>
                    </button>
                    <button class="btn btn-sm btn-outline-success" onclick="editLead('${lead.id}')">
                        <i class="fas fa-edit"></i>
                    </button>
                </td>
            </tr>
        `;
    });
    $('#leads-table-body').html(html);
}

// 订单页面初始化
function initOrdersPage() {
    loadOrdersData(1);
    
    $('#btn-search-order').click(() => loadOrdersData(1));
    $('#order-status').change(() => loadOrdersData(1));
}

async function loadOrdersData(page) {
    const keyword = $('#order-search').val();
    const status = $('#order-status').val();
    
    const params = { page, page_size: 15 };
    if (keyword) params.keyword = keyword;
    if (status) params.status = status;
    
    const response = await api.get('/orders', params);
    
    if (response.code === 200 && response.data) {
        renderOrdersTable(response.data.list);
        renderPagination('orders', response.data, loadOrdersData);
    }
}

function renderOrdersTable(orders) {
    if (!orders || orders.length === 0) {
        $('#orders-table-body').html('<tr><td colspan="9" class="text-center text-muted">暂无数据</td></tr>');
        return;
    }
    
    let html = '';
    orders.forEach(order => {
        html += `
            <tr>
                <td>${order.order_no}</td>
                <td>${order.order_type_name || order.order_type}</td>
                <td>${order.customer_name || '-'}</td>
                <td>${order.contact_phone || '-'}</td>
                <td>${order.item_count}</td>
                <td class="text-danger font-weight-bold">${utils.formatMoney(order.total_amount)}</td>
                <td>${getStatusBadge('order_status', order.status)}</td>
                <td>${utils.formatDate(order.created_at)}</td>
                <td>
                    <button class="btn btn-sm btn-outline-primary" onclick="viewOrder('${order.id}')">
                        <i class="fas fa-eye"></i>
                    </button>
                </td>
            </tr>
        `;
    });
    $('#orders-table-body').html(html);
}

// 工单页面初始化
function initTicketsPage() {
    loadTicketsData(1);
    
    $('#btn-search-ticket').click(() => loadTicketsData(1));
}

async function loadTicketsData(page) {
    const params = { page, page_size: 15 };
    const keyword = $('#ticket-search').val();
    const type = $('#ticket-type').val();
    const status = $('#ticket-status').val();
    const priority = $('#ticket-priority').val();
    
    if (keyword) params.keyword = keyword;
    if (type) params.ticket_type = type;
    if (status) params.status = status;
    if (priority) params.priority = priority;
    
    const response = await api.get('/tickets', params);
    
    if (response.code === 200 && response.data) {
        renderTicketsTable(response.data.list);
        renderPagination('tickets', response.data, loadTicketsData);
    }
}

function renderTicketsTable(tickets) {
    if (!tickets || tickets.length === 0) {
        $('#tickets-table-body').html('<tr><td colspan="8" class="text-center text-muted">暂无数据</td></tr>');
        return;
    }
    
    let html = '';
    tickets.forEach(ticket => {
        html += `
            <tr>
                <td>${ticket.ticket_no}</td>
                <td>${ticket.ticket_type_name || ticket.ticket_type}</td>
                <td title="${ticket.title}">${utils.truncate(ticket.title, 25)}</td>
                <td>${getStatusBadge('ticket_priority', ticket.priority)}</td>
                <td>${getStatusBadge('ticket_status', ticket.status)}</td>
                <td>${ticket.assigned_to || '<span class="text-muted">未分配</span>'}</td>
                <td>${utils.formatDate(ticket.created_at)}</td>
                <td>
                    <button class="btn btn-sm btn-outline-primary" onclick="viewTicket('${ticket.id}')">
                        <i class="fas fa-eye"></i>
                    </button>
                    <button class="btn btn-sm btn-outline-success" onclick="assignTicket('${ticket.id}')">
                        <i class="fas fa-user"></i>
                    </button>
                </td>
            </tr>
        `;
    });
    $('#tickets-table-body').html(html);
}

// 商品页面初始化
function initProductsPage() {
    loadProductsData(1);
    
    $('#btn-search-product').click(() => loadProductsData(1));
    $('#btn-add-product').click(() => showAddProduct());
}

async function loadProductsData(page) {
    const keyword = $('#product-search').val();
    const params = { page, page_size: 15 };
    if (keyword) params.keyword = keyword;
    
    const response = await api.get('/products', params);
    
    if (response.code === 200 && response.data) {
        renderProductsTable(response.data.items);
        renderPagination('products', response.data, loadProductsData);
    }
}

function renderProductsTable(products) {
    if (!products || products.length === 0) {
        $('#products-table-body').html('<tr><td colspan="9" class="text-center text-muted">暂无数据</td></tr>');
        return;
    }
    
    let html = '';
    products.forEach(p => {
        html += `
            <tr>
                <td>${p.sku}</td>
                <td>${p.name}</td>
                <td>${p.category || '-'}</td>
                <td>${p.brand || '-'}</td>
                <td class="text-danger">¥${(p.price || 0).toFixed(2)}</td>
                <td>${p.unit || '个'}</td>
                <td>${p.stock || 0}</td>
                <td>${p.status === 1 ? '<span class="badge badge-success">上架</span>' : '<span class="badge badge-secondary">下架</span>'}</td>
                <td>
                    <button class="btn btn-sm btn-outline-primary mr-1" onclick="editProduct('${p.id}')" title="编辑">
                        <i class="fas fa-edit"></i>
                    </button>
                    <button class="btn btn-sm btn-outline-danger" onclick="deleteProduct('${p.id}')" title="删除">
                        <i class="fas fa-trash"></i>
                    </button>
                </td>
            </tr>
        `;
    });
    $('#products-table-body').html(html);
}

// 服务页面初始化
function initServicesPage() {
    loadServicesData(1);
    
    $('#btn-search-service').click(() => loadServicesData(1));
}

async function loadServicesData(page) {
    const keyword = $('#service-search').val();
    const params = { page, page_size: 15 };
    if (keyword) params.keyword = keyword;
    
    const response = await api.get('/services', params);
    
    if (response.code === 200 && response.data) {
        renderServicesTable(response.data.items);
        renderPagination('services', response.data, loadServicesData);
    }
}

function renderServicesTable(services) {
    if (!services || services.length === 0) {
        $('#services-table-body').html('<tr><td colspan="7" class="text-center text-muted">暂无数据</td></tr>');
        return;
    }
    
    let html = '';
    services.forEach(s => {
        html += `
            <tr>
                <td>${s.code}</td>
                <td>${s.name}</td>
                <td>${s.category || '-'}</td>
                <td class="text-danger">${utils.formatMoney(s.price)}</td>
                <td>${s.unit}</td>
                <td>${s.estimated_time || '-'}</td>
                <td>
                    <button class="btn btn-sm btn-outline-primary" onclick="editService('${s.id}')">
                        <i class="fas fa-edit"></i>
                    </button>
                </td>
            </tr>
        `;
    });
    $('#services-table-body').html(html);
}

// 知识库页面初始化
function initKnowledgePage() {
    loadKnowledgeData(1);
    
    $('#btn-search-knowledge').click(() => loadKnowledgeData(1));
    $('#btn-add-knowledge').click(() => showAddKnowledge());
}

async function loadKnowledgeData(page) {
    const keyword = $('#knowledge-search').val();
    const type = $('#knowledge-type').val();
    const params = { page, page_size: 15 };
    if (keyword) params.keyword = keyword;
    if (type) params.type = type;
    
    const response = await api.get('/knowledge', params);
    
    if (response.code === 200 && response.data) {
        renderKnowledgeTable(response.data.list);
        renderPagination('knowledge', response.data, loadKnowledgeData);
    }
}

function renderKnowledgeTable(items) {
    if (!items || items.length === 0) {
        $('#knowledge-table-body').html('<tr><td colspan="6" class="text-center text-muted">暂无数据</td></tr>');
        return;
    }
    
    let html = '';
    items.forEach(item => {
        html += `
            <tr>
                <td title="${item.title}">${utils.truncate(item.title, 30)}</td>
                <td>${item.type}</td>
                <td>${item.category || '-'}</td>
                <td>${(item.keywords || []).join(', ')}</td>
                <td>${item.views || 0}</td>
                <td>
                    <button class="btn btn-sm btn-outline-primary" onclick="editKnowledge('${item.id}')">
                        <i class="fas fa-edit"></i>
                    </button>
                    <button class="btn btn-sm btn-outline-danger" onclick="deleteKnowledge('${item.id}')">
                        <i class="fas fa-trash"></i>
                    </button>
                </td>
            </tr>
        `;
    });
    $('#knowledge-table-body').html(html);
}

// 对话记录页面初始化
function initConversationsPage() {
    loadConversationsData(1);
    
    $('#btn-search-conv').click(() => loadConversationsData(1));
}

async function loadConversationsData(page) {
    const params = { page, page_size: 15 };
    
    const response = await api.get('/chat/topics', params);
    
    if (response.code === 200 && response.data) {
        renderConversationsTable(response.data);
        renderPagination('conversations', { total: response.data.length, page, page_size: 15 }, loadConversationsData);
    } else {
        $('#conversations-table-body').html('<tr><td colspan="7" class="text-center text-muted">加载失败</td></tr>');
    }
}

function renderConversationsTable(topics) {
    if (!topics || topics.length === 0) {
        $('#conversations-table-body').html('<tr><td colspan="7" class="text-center text-muted">暂无数据</td></tr>');
        return;
    }
    
    let html = '';
    topics.forEach(topic => {
        const keywords = (topic.keywords || []).slice(0, 3).join(', ');
        html += `
            <tr>
                <td>${topic.id}</td>
                <td>-</td>
                <td>${topic.message_count}</td>
                <td>对话</td>
                <td>${utils.formatDate(topic.last_message_at)}</td>
                <td title="${keywords}">${utils.truncate(keywords, 30) || '综合咨询'}</td>
                <td>
                    <button class="btn btn-sm btn-outline-primary" onclick="viewConversation('${topic.id}')">
                        <i class="fas fa-eye"></i>
                    </button>
                </td>
            </tr>
        `;
    });
    $('#conversations-table-body').html(html);
}

// 渲染分页
function renderPagination(type, data, loadFn) {
    const total = data.total;
    const pageSize = data.page_size;
    const current = data.page;
    const totalPages = Math.ceil(total / pageSize);
    
    if (totalPages <= 1) {
        $(`#${type}-pagination`).html('');
        return;
    }
    
    let html = '';
    
    // 上一页
    html += `<li class="page-item ${current === 1 ? 'disabled' : ''}">
        <a class="page-link" href="#" data-page="${current - 1}">上一页</a></li>`;
    
    // 页码
    for (let i = 1; i <= totalPages; i++) {
        if (i === 1 || i === totalPages || (i >= current - 2 && i <= current + 2)) {
            html += `<li class="page-item ${i === current ? 'active' : ''}">
                <a class="page-link" href="#" data-page="${i}">${i}</a></li>`;
        } else if (i === current - 3 || i === current + 3) {
            html += '<li class="page-item disabled"><span class="page-link">...</span></li>';
        }
    }
    
    // 下一页
    html += `<li class="page-item ${current === totalPages ? 'disabled' : ''}">
        <a class="page-link" href="#" data-page="${current + 1}">下一页</a></li>`;
    
    $(`#${type}-pagination`).html(html);
    
    // 绑定点击事件
    $(`#${type}-pagination .page-link`).click(function(e) {
        e.preventDefault();
        const page = $(this).data('page');
        if (page && page !== current) {
            loadFn(page);
        }
    });
}

// 模板相关函数
function downloadTemplate(type) {
    const urls = {
        products: API_CONFIG.baseURL + '/templates/products/download',
        services: API_CONFIG.baseURL + '/templates/services/download',
        knowledge: API_CONFIG.baseURL + '/templates/knowledge/download'
    };
    
    window.open(urls[type], '_blank');
}

async function importProducts(fileInput) {
    if (!fileInput.files[0]) return;
    
    const formData = new FormData();
    formData.append('file', fileInput.files[0]);
    
    const token = localStorage.getItem('admin_token');
    
    try {
        const response = await fetch(API_CONFIG.baseURL + '/templates/products/import', {
            method: 'POST',
            headers: { 'Authorization': 'Bearer ' + token },
            body: formData
        });
        const result = await response.json();
        alert(result.msg);
        if (result.code === 200) {
            loadProductsData(1);
        }
    } catch (e) {
        alert('导入失败: ' + e.message);
    }
    
    fileInput.value = '';
}

async function importServices(fileInput) {
    if (!fileInput.files[0]) return;
    
    const formData = new FormData();
    formData.append('file', fileInput.files[0]);
    
    const token = localStorage.getItem('admin_token');
    
    try {
        const response = await fetch(API_CONFIG.baseURL + '/templates/services/import', {
            method: 'POST',
            headers: { 'Authorization': 'Bearer ' + token },
            body: formData
        });
        const result = await response.json();
        alert(result.msg);
        if (result.code === 200) {
            loadServicesData(1);
        }
    } catch (e) {
        alert('导入失败: ' + e.message);
    }
    
    fileInput.value = '';
}

async function importKnowledge(fileInput) {
    if (!fileInput.files[0]) return;
    
    const formData = new FormData();
    formData.append('file', fileInput.files[0]);
    
    const token = localStorage.getItem('admin_token');
    
    try {
        const response = await fetch(API_CONFIG.baseURL + '/templates/knowledge/import', {
            method: 'POST',
            headers: { 'Authorization': 'Bearer ' + token },
            body: formData
        });
        const result = await response.json();
        alert(result.msg);
        if (result.code === 200) {
            loadKnowledgeData(1);
        }
    } catch (e) {
        alert('导入失败: ' + e.message);
    }
    
    fileInput.value = '';
}

// 设置相关函数
function saveNotifySettings() {
    alert('通知设置已保存');
}

function saveAISettings() {
    alert('AI设置已保存');
}

function changePassword() {
    const newPwd = $('#new-password').val();
    if (!newPwd) {
        alert('请输入新密码');
        return;
    }
    alert('密码修改功能开发中');
}

// 查看详情函数（占位）
let currentLeadId = null;

async function viewLead(id) {
    currentLeadId = id;
    const modal = new bootstrap.Modal(document.getElementById('leadDetailModal'));
    modal.show();
    
    try {
        const response = await api.get(`/leads/${id}`);
        if (response.code === 200 && response.data) {
            renderLeadDetail(response.data);
        } else {
            $('#leadDetailContent').html('<div class="alert alert-danger">加载失败</div>');
        }
    } catch (e) {
        $('#leadDetailContent').html('<div class="alert alert-danger">网络错误</div>');
    }
}

function renderLeadDetail(lead) {
    const statusOptions = ['new', 'contacted', 'qualified', 'proposal', 'negotiating', 'won', 'lost'];
    const statusNames = ['新线索', '已联系', '已qualified', '方案已发', '谈判中', '已成交', '已流失'];
    let statusHtml = '<select class="form-control" id="lead-status">';
    statusOptions.forEach((s, i) => {
        statusHtml += `<option value="${s}" ${lead.status === s ? 'selected' : ''}>${statusNames[i]}</option>`;
    });
    statusHtml += '</select>';
    
    $('#leadDetailContent').html(`
        <input type="hidden" id="edit-lead-id" value="${lead.id}">
        <div class="row">
            <div class="col-md-6">
                <table class="table table-sm">
                    <tr><th width="100">商机编号</th><td>${lead.lead_no}</td></tr>
                    <tr><th>客户姓名</th><td><input type="text" class="form-control" id="lead-customer-name" value="${lead.customer_name || ''}"></td></tr>
                    <tr><th>联系电话</th><td><input type="text" class="form-control" id="lead-phone" value="${lead.contact_phone || ''}"></td></tr>
                    <tr><th>意向类型</th><td>${lead.intent_type_name || lead.intent_type}</td></tr>
                </table>
            </div>
            <div class="col-md-6">
                <table class="table table-sm">
                    <tr><th width="100">状态</th><td>${statusHtml}</td></tr>
                    <tr><th>来源</th><td>${lead.source || '-'}</td></tr>
                    <tr><th>创建时间</th><td>${utils.formatDate(lead.created_at)}</td></tr>
                    <tr><th>负责人</th><td>${lead.assigned_info ? lead.assigned_info.username : '<span class="text-muted">未分配</span>'}</td></tr>
                </table>
            </div>
        </div>
        <div class="form-group">
            <label><strong>客户需求</strong></label>
            <textarea class="form-control" id="lead-demand" rows="3">${lead.demand || ''}</textarea>
        </div>
        <div class="form-group">
            <label><strong>处理备注</strong></label>
            <textarea class="form-control" id="lead-remark" rows="2">${lead.remark || ''}</textarea>
        </div>
        <div class="form-group">
            <label><strong>预估金额</strong></label>
            <input type="number" class="form-control" id="lead-amount" value="${lead.estimated_amount || 0}">
        </div>
    `);
}

$('#btn-update-lead').click(async function() {
    const id = $('#edit-lead-id').val();
    const data = {
        status: $('#lead-status').val(),
        customer_name: $('#lead-customer-name').val().trim(),
        contact_phone: $('#lead-phone').val().trim(),
        demand: $('#lead-demand').val().trim(),
        remark: $('#lead-remark').val().trim(),
        estimated_amount: parseFloat($('#lead-amount').val()) || 0
    };
    
    try {
        const response = await api.put(`/leads/${id}`, data);
        if (response.code === 200) {
            alert('更新成功');
            $('#leadDetailModal').modal('hide');
            loadLeadsData(1);
        } else {
            alert(response.detail || response.msg || '更新失败');
        }
    } catch (e) {
        alert('更新失败');
    }
});

function editLead(id) { viewLead(id); }
function viewOrder(id) { alert('查看订单: ' + id); }
let currentTicketId = null;

async function viewTicket(id) {
    currentTicketId = id;
    const modal = new bootstrap.Modal(document.getElementById('ticketDetailModal'));
    modal.show();
    
    try {
        const response = await api.get(`/tickets/${id}`);
        if (response.code === 200 && response.data) {
            renderTicketDetail(response.data);
        } else {
            $('#ticketDetailContent').html('<div class="alert alert-danger">加载失败</div>');
        }
    } catch (e) {
        $('#ticketDetailContent').html('<div class="alert alert-danger">网络错误</div>');
    }
}

function renderTicketDetail(ticket) {
    const statusClass = {
        'pending': 'warning',
        'processing': 'info',
        'resolved': 'success',
        'closed': 'secondary'
    }[ticket.status] || 'secondary';
    
    const priorityClass = {
        'low': 'secondary',
        'medium': 'info',
        'high': 'warning',
        'urgent': 'danger'
    }[ticket.priority] || 'info';
    
    $('#ticketDetailContent').html(`
        <div class="row">
            <div class="col-md-6">
                <table class="table table-sm">
                    <tr><th width="100">工单号</th><td>${ticket.ticket_no}</td></tr>
                    <tr><th>类型</th><td>${ticket.ticket_type_name}</td></tr>
                    <tr><th>标题</th><td>${ticket.title || '-'}</td></tr>
                    <tr><th>状态</th><td><span class="badge badge-${statusClass}">${ticket.status_name}</span></td></tr>
                </table>
            </div>
            <div class="col-md-6">
                <table class="table table-sm">
                    <tr><th width="100">优先级</th><td><span class="badge badge-${priorityClass}">${ticket.priority_name}</span></td></tr>
                    <tr><th>处理人</th><td>${ticket.assigned_info ? ticket.assigned_info.username : '<span class="text-muted">未分配</span>'}</td></tr>
                    <tr><th>创建时间</th><td>${utils.formatDate(ticket.created_at)}</td></tr>
                    <tr><th>更新时间</th><td>${utils.formatDate(ticket.updated_at)}</td></tr>
                </table>
            </div>
        </div>
        <div class="form-group">
            <label><strong>工单描述</strong></label>
            <div class="border rounded p-3 bg-light">${ticket.description || '无'}</div>
        </div>
        ${ticket.handler_remark ? `
        <div class="form-group">
            <label><strong>处理备注</strong></label>
            <div class="border rounded p-3">${ticket.handler_remark}</div>
        </div>
        ` : ''}
        ${ticket.metadata && Object.keys(ticket.metadata).length ? `
        <div class="form-group">
            <label><strong>附加信息</strong></label>
            <div class="border rounded p-3 small">
                ${Object.entries(ticket.metadata).map(([k, v]) => `<div><strong>${k}:</strong> ${v}</div>`).join('')}
            </div>
        </div>
        ` : ''}
    `);
    
    // 根据状态显示/隐藏按钮
    if (ticket.status === 'resolved' || ticket.status === 'closed') {
        $('#btn-resolve-ticket').hide();
    } else {
        $('#btn-resolve-ticket').show();
    }
}

async function assignTicket(id) {
    currentTicketId = id;
    const modal = new bootstrap.Modal(document.getElementById('assignTicketModal'));
    modal.show();
    
    // 加载管理员列表
    try {
        const response = await api.get('/admins', { page: 1, page_size: 100 });
        if (response.code === 200 && response.data) {
            const admins = response.data.list || [];
            let options = '<option value="">-- 请选择 --</option>';
            admins.forEach(admin => {
                options += `<option value="${admin.id}">${admin.username} ${admin.nickname ? '(' + admin.nickname + ')' : ''}</option>`;
            });
            $('#assign-admin-select').html(options);
        }
    } catch (e) {
        $('#assign-admin-select').html('<option value="">加载失败</option>');
    }
}

// 确认分配
$('#btn-confirm-assign').click(async function() {
    const adminId = $('#assign-admin-select').val();
    const remark = $('#assign-remark').val();
    
    if (!adminId) {
        alert('请选择处理人');
        return;
    }
    
    try {
        // 先更新处理备注
        if (remark) {
            await api.put(`/tickets/${currentTicketId}`, { handler_remark: remark });
        }
        // 再分配
        const response = await api.post(`/tickets/${currentTicketId}/assign`, { assigned_to: adminId });
        
        if (response.code === 200) {
            alert('分配成功');
            $('#assignTicketModal').modal('hide');
            loadTicketsData(1);
        } else {
            alert(response.msg || '分配失败');
        }
    } catch (e) {
        alert('分配失败');
    }
});

// 标记已解决
$('#btn-resolve-ticket').click(async function() {
    const remark = prompt('请输入处理备注（可选）:');
    
    try {
        const response = await api.post(`/tickets/${currentTicketId}/resolve`, { 
            handler_remark: remark || '' 
        });
        
        if (response.code === 200) {
            alert('工单已标记为已解决');
            $('#ticketDetailModal').modal('hide');
            loadTicketsData(1);
        } else {
            alert(response.msg || '操作失败');
        }
    } catch (e) {
        alert('操作失败');
    }
});
async function editProduct(id) {
    const modal = new bootstrap.Modal(document.getElementById('productModal'));
    document.getElementById('productModalTitle').textContent = '编辑商品';
    document.getElementById('edit-product-id').value = id;
    document.getElementById('product-sku').disabled = true;
    
    try {
        const response = await api.get(`/products/${id}`);
        if (response.code === 200 && response.data) {
            const p = response.data;
            $('#product-sku').val(p.sku);
            $('#product-name').val(p.name);
            $('#product-brand').val(p.brand || '');
            $('#product-category').val(p.category || '');
            $('#product-price').val(p.price || 0);
            $('#product-unit').val(p.unit || '个');
            $('#product-stock').val(p.stock || 0);
            $('#product-specs').val(p.specs || '');
            $('#product-desc').val(p.description || '');
        }
    } catch (e) {
        alert('加载商品信息失败');
        return;
    }
    
    modal.show();
}

function showAddProduct() {
    const modal = new bootstrap.Modal(document.getElementById('productModal'));
    document.getElementById('productModalTitle').textContent = '添加商品';
    document.getElementById('edit-product-id').value = '';
    document.getElementById('product-sku').disabled = false;
    
    $('#product-sku, #product-name, #product-brand, #product-category, #product-price, #product-unit, #product-stock, #product-specs, #product-desc').val('');
    $('#product-unit').val('个');
    $('#product-stock').val('0');
    
    modal.show();
}

$('#btn-save-product').click(async function() {
    const id = $('#edit-product-id').val();
    const data = {
        sku: $('#product-sku').val().trim(),
        name: $('#product-name').val().trim(),
        brand: $('#product-brand').val().trim(),
        category: $('#product-category').val().trim(),
        price: parseFloat($('#product-price').val()) || 0,
        unit: $('#product-unit').val().trim() || '个',
        stock: parseInt($('#product-stock').val()) || 0,
        specs: $('#product-specs').val().trim(),
        description: $('#product-desc').val().trim()
    };
    
    if (!data.sku || !data.name) {
        alert('SKU和商品名称不能为空');
        return;
    }
    
    try {
        let response;
        if (id) {
            response = await api.put(`/products/${id}`, data);
        } else {
            response = await api.post('/products', data);
        }
        
        if (response.code === 200) {
            alert(id ? '更新成功' : '添加成功');
            $('#productModal').modal('hide');
            loadProductsData(1);
        } else {
            alert(response.detail || response.msg || '操作失败');
        }
    } catch (e) {
        alert('操作失败');
    }
});

function deleteProduct(id) {
    $('#delete-target-id').val(id);
    $('#delete-target-type').val('product');
    $('#deleteConfirmText').text('确定要删除这个商品吗？此操作无法撤销。');
    new bootstrap.Modal(document.getElementById('confirmDeleteModal')).show();
}

$('#btn-confirm-delete').click(async function() {
    const type = $('#delete-target-type').val();
    const id = $('#delete-target-id').val();
    
    try {
        let response;
        if (type === 'product') response = await api.delete(`/products/${id}`);
        else if (type === 'service') response = await api.delete(`/services/${id}`);
        else if (type === 'knowledge') response = await api.delete(`/knowledge/${id}`);
        
        if (response && response.code === 200) {
            alert('删除成功');
            $('#confirmDeleteModal').modal('hide');
            if (type === 'product') loadProductsData(1);
            else if (type === 'service') loadServicesData(1);
            else if (type === 'knowledge') loadKnowledgeData(1);
        } else {
            alert((response && response.msg) || '删除失败');
        }
    } catch (e) {
        alert('删除失败');
    }
});

// 知识库管理
async function editKnowledge(id) {
    const modal = new bootstrap.Modal(document.getElementById('knowledgeModal'));
    document.getElementById('knowledgeModalTitle').textContent = '编辑知识';
    document.getElementById('edit-knowledge-id').value = id;
    
    try {
        const response = await api.get(`/knowledge/${id}`);
        if (response.code === 200 && response.data) {
            const k = response.data;
            $('#knowledge-title').val(k.title);
            $('#knowledge-type').val(k.type || 'article');
            $('#knowledge-category').val(k.category || '');
            $('#knowledge-keywords').val((k.keywords || []).join(', '));
            $('#knowledge-content').val(k.content || '');
        }
    } catch (e) {
        alert('加载知识信息失败');
        return;
    }
    
    modal.show();
}

function showAddKnowledge() {
    const modal = new bootstrap.Modal(document.getElementById('knowledgeModal'));
    document.getElementById('knowledgeModalTitle').textContent = '添加知识';
    document.getElementById('edit-knowledge-id').value = '';
    $('#knowledge-title, #knowledge-category, #knowledge-keywords, #knowledge-content').val('');
    $('#knowledge-type').val('article');
    modal.show();
}

$('#btn-save-knowledge').click(async function() {
    const id = $('#edit-knowledge-id').val();
    const data = {
        title: $('#knowledge-title').val().trim(),
        content: $('#knowledge-content').val().trim(),
        type: $('#knowledge-type').val(),
        category: $('#knowledge-category').val().trim(),
        keywords: $('#knowledge-keywords').val().trim()
    };
    
    if (!data.title || !data.content) {
        alert('标题和内容不能为空');
        return;
    }
    
    try {
        let response;
        if (id) {
            response = await api.put(`/knowledge/${id}`, data);
        } else {
            response = await api.post('/knowledge', data);
        }
        
        if (response.code === 200) {
            alert(id ? '更新成功' : '添加成功');
            $('#knowledgeModal').modal('hide');
            loadKnowledgeData(1);
        } else {
            alert(response.detail || response.msg || '操作失败');
        }
    } catch (e) {
        alert('操作失败');
    }
});

function editService(id) { alert('编辑服务: ' + id); }

function deleteKnowledge(id) {
    $('#delete-target-id').val(id);
    $('#delete-target-type').val('knowledge');
    $('#deleteConfirmText').text('确定要删除这条知识吗？此操作无法撤销。');
    new bootstrap.Modal(document.getElementById('confirmDeleteModal')).show();
}

async function viewConversation(topicId) {
    const modal = new bootstrap.Modal(document.getElementById('convDetailModal'));
    modal.show();
    
    try {
        const response = await api.get(`/chat/topics/${topicId}/messages`);
        if (response.code === 200 && response.data) {
            renderConversationDetail(response.data);
        } else {
            $('#convDetailContent').html('<div class="alert alert-danger">加载失败</div>');
        }
    } catch (e) {
        $('#convDetailContent').html('<div class="alert alert-danger">网络错误</div>');
    }
}

function renderConversationDetail(data) {
    const messages = data.messages || [];
    
    if (messages.length === 0) {
        $('#convDetailContent').html('<div class="alert alert-info">暂无消息记录</div>');
        return;
    }
    
    let html = `<div class="mb-3 p-3 bg-light rounded">
        <strong>话题：</strong>${data.topic || '未知话题'}<br>
        <strong>摘要：</strong>${data.summary || '无'}
    </div>`;
    
    messages.forEach(msg => {
        const sender = msg.sender_type === 'user' ? '用户' : 'AI助手';
        const align = msg.sender_type === 'user' ? 'flex-row-reverse' : '';
        const bgClass = msg.sender_type === 'user' ? 'bg-primary text-white' : 'bg-light';
        const time = msg.created_at ? new Date(msg.created_at).toLocaleString('zh-CN') : '';
        
        html += `
            <div class="d-flex mb-3 ${align}">
                <div class="mr-2">
                    <span class="badge badge-${msg.sender_type === 'user' ? 'primary' : 'info'}">${sender}</span>
                </div>
                <div class="border rounded p-2 ${bgClass}" style="max-width: 75%;">
                    <div style="white-space: pre-wrap;">${escapeHtml(msg.content || '')}</div>
                    ${msg.reply_type === 'quote' && msg.quote_data ? `
                        <div class="mt-2 p-2 bg-white rounded text-dark small">
                            <strong>报价：</strong>${msg.quote_data.product_name || ''}<br>
                            原价: ¥${(msg.quote_data.original_price || 0).toFixed(2)} → 
                            报价: ¥${(msg.quote_data.discount_price || 0).toFixed(2)}
                        </div>
                    ` : ''}
                    ${time ? `<small class="d-block mt-1 text-muted">${time}</small>` : ''}
                </div>
            </div>
        `;
    });
    
    $('#convDetailContent').html(html);
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML.replace(/\n/g, '<br>');
}

// ==================== 管理员管理 ====================

async function loadAdmins() {
    return `
        <h4 class="page-title"><i class="fas fa-user-shield mr-2"></i>管理员管理</h4>
        
        <div class="card">
            <div class="card-header d-flex justify-content-between">
                <div class="d-flex align-items-center">
                    <input type="text" class="form-control mr-2" id="admin-search" placeholder="搜索管理员..." style="width: 200px;">
                    <button class="btn btn-primary" id="btn-search-admin">
                        <i class="fas fa-search mr-1"></i>搜索
                    </button>
                </div>
                <button class="btn btn-success" id="btn-add-admin">
                    <i class="fas fa-plus mr-1"></i>添加管理员
                </button>
            </div>
            <div class="card-body p-0">
                <div class="table-responsive">
                    <table class="table table-hover mb-0">
                        <thead>
                            <tr>
                                <th>用户名</th>
                                <th>姓名</th>
                                <th>手机</th>
                                <th>角色</th>
                                <th>状态</th>
                                <th>最后登录</th>
                                <th>操作</th>
                            </tr>
                        </thead>
                        <tbody id="admins-table-body">
                            <tr><td colspan="7" class="text-center py-4">加载中...</td></tr>
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    `;
}

function initAdminsPage() {
    loadAdminsData();
    
    $('#btn-search-admin').click(() => loadAdminsData());
    $('#btn-add-admin').click(() => showAddAdminModal());
}

async function loadAdminsData() {
    const response = await api.get('/admin/admins');
    
    if (response.code === 200 && response.data) {
        renderAdminsTable(response.data);
    } else {
        $('#admins-table-body').html('<tr><td colspan="7" class="text-center text-danger">加载失败</td></tr>');
    }
}

function renderAdminsTable(admins) {
    if (!admins || admins.length === 0) {
        $('#admins-table-body').html('<tr><td colspan="7" class="text-center text-muted">暂无数据</td></tr>');
        return;
    }
    
    let html = '';
    admins.forEach(admin => {
        html += `
            <tr>
                <td>${admin.username}</td>
                <td>${admin.real_name || '-'}</td>
                <td>${admin.phone || '-'}</td>
                <td><span class="badge badge-info">${admin.role || '未分配'}</span></td>
                <td>${admin.status === 1 ? '<span class="badge badge-success">正常</span>' : '<span class="badge badge-secondary">禁用</span>'}</td>
                <td>${utils.formatDate(admin.last_login_at)}</td>
                <td>
                    <button class="btn btn-sm btn-outline-primary" onclick="editAdmin('${admin.id}')">
                        <i class="fas fa-edit"></i>
                    </button>
                    <button class="btn btn-sm btn-outline-warning" onclick="resetAdminPassword('${admin.id}')">
                        <i class="fas fa-key"></i>
                    </button>
                    ${admin.username !== 'admin' ? `
                    <button class="btn btn-sm btn-outline-danger" onclick="deleteAdmin('${admin.id}')">
                        <i class="fas fa-trash"></i>
                    </button>
                    ` : ''}
                </td>
            </tr>
        `;
    });
    $('#admins-table-body').html(html);
}

function showAddAdminModal() {
    const modal = `
        <div class="modal fade" id="add-admin-modal">
            <div class="modal-dialog">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title">添加管理员</h5>
                        <button type="button" class="close" data-dismiss="modal">&times;</button>
                    </div>
                    <div class="modal-body">
                        <div class="form-group">
                            <label>用户名</label>
                            <input type="text" class="form-control" id="new-admin-username" required>
                        </div>
                        <div class="form-group">
                            <label>密码</label>
                            <input type="password" class="form-control" id="new-admin-password" required>
                        </div>
                        <div class="form-group">
                            <label>姓名</label>
                            <input type="text" class="form-control" id="new-admin-realname">
                        </div>
                        <div class="form-group">
                            <label>手机</label>
                            <input type="text" class="form-control" id="new-admin-phone">
                        </div>
                        <div class="form-group">
                            <label>角色</label>
                            <select class="form-control" id="new-admin-role">
                                <option value="">选择角色</option>
                            </select>
                        </div>
                    </div>
                    <div class="modal-footer">
                        <button type="button" class="btn btn-secondary" data-dismiss="modal">取消</button>
                        <button type="button" class="btn btn-primary" onclick="saveNewAdmin()">保存</button>
                    </div>
                </div>
            </div>
        </div>
    `;
    
    $('body').append(modal);
    $('#add-admin-modal').modal('show');
    
    loadRolesForSelect();
    
    $('#add-admin-modal').on('hidden.bs.modal', function() {
        $(this).remove();
    });
}

async function loadRolesForSelect() {
    const response = await api.get('/admin/roles');
    if (response.code === 200 && response.data) {
        let options = '<option value="">选择角色</option>';
        response.data.forEach(role => {
            options += `<option value="${role.id}">${role.name}</option>`;
        });
        $('#new-admin-role').html(options);
    }
}

async function saveNewAdmin() {
    const username = $('#new-admin-username').val();
    const password = $('#new-admin-password').val();
    const real_name = $('#new-admin-realname').val();
    const phone = $('#new-admin-phone').val();
    const role_id = $('#new-admin-role').val();
    
    if (!username || !password) {
        alert('请填写用户名和密码');
        return;
    }
    
    const data = { username, password, real_name, phone, role_id };
    const response = await api.post('/admin/admins', data);
    
    if (response.code === 200) {
        alert('管理员创建成功');
        $('#add-admin-modal').modal('hide');
        loadAdminsData();
    } else {
        alert(response.msg || '创建失败');
    }
}

async function editAdmin(id) {
    const response = await api.get('/admin/admins/' + id);
    if (response.code !== 200) {
        alert('获取管理员信息失败');
        return;
    }
    
    const admin = response.data;
    const rolesResponse = await api.get('/admin/roles');
    let roleOptions = '<option value="">选择角色</option>';
    if (rolesResponse.code === 200) {
        rolesResponse.data.forEach(role => {
            const selected = role.id === admin.role_id ? 'selected' : '';
            roleOptions += `<option value="${role.id}" ${selected}>${role.name}</option>`;
        });
    }
    
    const modal = `
        <div class="modal fade" id="edit-admin-modal">
            <div class="modal-dialog">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title">编辑管理员</h5>
                        <button type="button" class="close" data-dismiss="modal">&times;</button>
                    </div>
                    <div class="modal-body">
                        <div class="form-group">
                            <label>用户名</label>
                            <input type="text" class="form-control" value="${admin.username}" readonly>
                        </div>
                        <div class="form-group">
                            <label>姓名</label>
                            <input type="text" class="form-control" id="edit-admin-realname" value="${admin.real_name || ''}">
                        </div>
                        <div class="form-group">
                            <label>手机</label>
                            <input type="text" class="form-control" id="edit-admin-phone" value="${admin.phone || ''}">
                        </div>
                        <div class="form-group">
                            <label>角色</label>
                            <select class="form-control" id="edit-admin-role">
                                ${roleOptions}
                            </select>
                        </div>
                        <div class="form-group">
                            <label>状态</label>
                            <select class="form-control" id="edit-admin-status">
                                <option value="1" ${admin.status === 1 ? 'selected' : ''}>正常</option>
                                <option value="0" ${admin.status === 0 ? 'selected' : ''}>禁用</option>
                            </select>
                        </div>
                    </div>
                    <div class="modal-footer">
                        <button type="button" class="btn btn-secondary" data-dismiss="modal">取消</button>
                        <button type="button" class="btn btn-primary" onclick="saveEditAdmin('${id}')">保存</button>
                    </div>
                </div>
            </div>
        </div>
    `;
    
    $('body').append(modal);
    $('#edit-admin-modal').modal('show');
    
    $('#edit-admin-modal').on('hidden.bs.modal', function() {
        $(this).remove();
    });
}

async function saveEditAdmin(id) {
    const real_name = $('#edit-admin-realname').val();
    const phone = $('#edit-admin-phone').val();
    const role_id = $('#edit-admin-role').val();
    const status = parseInt($('#edit-admin-status').val());
    
    const data = { real_name, phone, role_id, status };
    const response = await api.put('/admin/admins/' + id, data);
    
    if (response.code === 200) {
        alert('更新成功');
        $('#edit-admin-modal').modal('hide');
        loadAdminsData();
    } else {
        alert(response.msg || '更新失败');
    }
}

async function resetAdminPassword(id) {
    const newPassword = prompt('请输入新密码:');
    if (!newPassword || newPassword.length < 6) {
        if (newPassword) alert('密码长度不能少于6位');
        return;
    }
    
    const response = await api.put('/admin/admins/' + id + '/password', { new_password: newPassword });
    
    if (response.code === 200) {
        alert('密码重置成功');
    } else {
        alert(response.msg || '密码重置失败');
    }
}

function deleteAdmin(id) {
    if (!confirm('确定删除该管理员吗？')) return;
    
    api.delete('/admin/admins/' + id).then(res => {
        if (res.code === 200) {
            alert('删除成功');
            loadAdminsData();
        } else {
            alert(res.msg || '删除失败');
        }
    });
}

// ==================== 角色管理 ====================

async function loadRoles() {
    return `
        <h4 class="page-title"><i class="fas fa-user-tag mr-2"></i>角色管理</h4>
        
        <div class="card">
            <div class="card-header d-flex justify-content-between">
                <h5 class="mb-0">角色列表</h5>
                <div>
                    <button class="btn btn-info btn-sm mr-2" id="btn-init-roles">
                        <i class="fas fa-magic mr-1"></i>初始化默认角色
                    </button>
                    <button class="btn btn-success" id="btn-add-role">
                        <i class="fas fa-plus mr-1"></i>添加角色
                    </button>
                </div>
            </div>
            <div class="card-body p-0">
                <div class="table-responsive">
                    <table class="table table-hover mb-0">
                        <thead>
                            <tr>
                                <th>角色名称</th>
                                <th>编码</th>
                                <th>描述</th>
                                <th>权限数</th>
                                <th>管理员数</th>
                                <th>操作</th>
                            </tr>
                        </thead>
                        <tbody id="roles-table-body">
                            <tr><td colspan="6" class="text-center py-4">加载中...</td></tr>
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
        
        <div class="card mt-4">
            <div class="card-header">
                <h5 class="mb-0"><i class="fas fa-key mr-2"></i>权限说明</h5>
            </div>
            <div class="card-body" id="permissions-info">
                <div class="text-center"><div class="loading"></div></div>
            </div>
        </div>
    `;
}

function initRolesPage() {
    loadRolesData();
    loadPermissionsInfo();
    
    $('#btn-add-role').click(() => showAddRoleModal());
    $('#btn-init-roles').click(() => initDefaultRoles());
}

async function loadRolesData() {
    const response = await api.get('/admin/roles');
    
    if (response.code === 200 && response.data) {
        renderRolesTable(response.data);
    } else {
        $('#roles-table-body').html('<tr><td colspan="6" class="text-center text-danger">加载失败</td></tr>');
    }
}

async function loadPermissionsInfo() {
    const response = await api.get('/admin/permissions');
    
    if (response.code === 200 && response.data) {
        let html = '<div class="row">';
        for (const [groupKey, group] of Object.entries(response.data.groups)) {
            html += `
                <div class="col-md-4 mb-3">
                    <div class="card">
                        <div class="card-header py-2">
                            <strong><i class="fas ${group.icon} mr-1"></i>${group.name}</strong>
                        </div>
                        <div class="card-body py-2">
                            ${group.permissions.map(p => `<span class="badge badge-light mr-1 mb-1">${p}</span>`).join('')}
                        </div>
                    </div>
                </div>
            `;
        }
        html += '</div>';
        $('#permissions-info').html(html);
    }
}

function renderRolesTable(roles) {
    if (!roles || roles.length === 0) {
        $('#roles-table-body').html('<tr><td colspan="6" class="text-center text-muted">暂无角色</td></tr>');
        return;
    }
    
    let html = '';
    roles.forEach(role => {
        const permCount = role.permissions.includes('*') ? '全部' : role.permissions.length;
        const isSuperAdmin = role.code === 'super_admin';
        
        html += `
            <tr>
                <td>${role.name}</td>
                <td><code>${role.code}</code></td>
                <td>${role.description || '-'}</td>
                <td>${permCount}</td>
                <td>-</td>
                <td>
                    <button class="btn btn-sm btn-outline-primary" onclick="editRole('${role.id}')">
                        <i class="fas fa-edit"></i>编辑
                    </button>
                    ${!isSuperAdmin ? `
                    <button class="btn btn-sm btn-outline-danger" onclick="deleteRole('${role.id}')">
                        <i class="fas fa-trash"></i>删除
                    </button>
                    ` : ''}
                </td>
            </tr>
        `;
    });
    $('#roles-table-body').html(html);
}

async function showAddRoleModal() {
    const permResponse = await api.get('/admin/permissions');
    if (permResponse.code !== 200) {
        alert('获取权限信息失败');
        return;
    }
    
    let permHtml = '';
    for (const [groupKey, group] of Object.entries(permResponse.data.groups)) {
        permHtml += `
            <div class="form-check">
                <input class="form-check-input" type="checkbox" id="perm-group-${groupKey}" onclick="toggleGroupPermissions('${groupKey}')">
                <label class="form-check-label font-weight-bold" for="perm-group-${groupKey}">
                    <i class="fas ${group.icon} mr-1"></i>${group.name}
                </label>
            </div>
            <div class="ml-4 mb-2" id="perms-${groupKey}">
                ${group.permissions.map(p => `
                    <div class="form-check">
                        <input class="form-check-input perm-checkbox perm-group-${groupKey}" type="checkbox" value="${p}" id="perm-${p}">
                        <label class="form-check-label" for="perm-${p}">${p}</label>
                    </div>
                `).join('')}
            </div>
        `;
    }
    
    const modal = `
        <div class="modal fade" id="add-role-modal">
            <div class="modal-dialog modal-lg">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title">添加角色</h5>
                        <button type="button" class="close" data-dismiss="modal">&times;</button>
                    </div>
                    <div class="modal-body">
                        <div class="row">
                            <div class="col-md-4">
                                <div class="form-group">
                                    <label>角色名称</label>
                                    <input type="text" class="form-control" id="new-role-name" required>
                                </div>
                                <div class="form-group">
                                    <label>角色编码</label>
                                    <input type="text" class="form-control" id="new-role-code" required>
                                    <small class="text-muted">唯一标识，如: manager</small>
                                </div>
                                <div class="form-group">
                                    <label>描述</label>
                                    <textarea class="form-control" id="new-role-desc" rows="2"></textarea>
                                </div>
                            </div>
                            <div class="col-md-8">
                                <label>权限配置</label>
                                <div class="border rounded p-3" style="max-height: 400px; overflow-y: auto;">
                                    ${permHtml}
                                </div>
                            </div>
                        </div>
                    </div>
                    <div class="modal-footer">
                        <button type="button" class="btn btn-secondary" data-dismiss="modal">取消</button>
                        <button type="button" class="btn btn-primary" onclick="saveNewRole()">保存</button>
                    </div>
                </div>
            </div>
        </div>
    `;
    
    $('body').append(modal);
    $('#add-role-modal').modal('show');
    
    $('#add-role-modal').on('hidden.bs.modal', function() {
        $(this).remove();
    });
}

function toggleGroupPermissions(groupKey) {
    const checked = $(`#perm-group-${groupKey}`).is(':checked');
    $(`.perm-group-${groupKey}`).prop('checked', checked);
}

async function saveNewRole() {
    const name = $('#new-role-name').val();
    const code = $('#new-role-code').val();
    const description = $('#new-role-desc').val();
    
    if (!name || !code) {
        alert('请填写角色名称和编码');
        return;
    }
    
    const permissions = [];
    $('.perm-checkbox:checked').each(function() {
        permissions.push($(this).val());
    });
    
    const response = await api.post('/admin/roles', { name, code, description, permissions });
    
    if (response.code === 200) {
        alert('角色创建成功');
        $('#add-role-modal').modal('hide');
        loadRolesData();
    } else {
        alert(response.msg || '创建失败');
    }
}

async function editRole(id) {
    const roleResponse = await api.get('/admin/roles/' + id);
    const permResponse = await api.get('/admin/permissions');
    
    if (roleResponse.code !== 200 || permResponse.code !== 200) {
        alert('获取信息失败');
        return;
    }
    
    const role = roleResponse.data;
    let permHtml = '';
    for (const [groupKey, group] of Object.entries(permResponse.data.groups)) {
        permHtml += `
            <div class="form-check">
                <input class="form-check-input" type="checkbox" id="edit-perm-group-${groupKey}" onclick="toggleEditGroupPermissions('${groupKey}')">
                <label class="form-check-label font-weight-bold" for="edit-perm-group-${groupKey}">
                    <i class="fas ${group.icon} mr-1"></i>${group.name}
                </label>
            </div>
            <div class="ml-4 mb-2" id="edit-perms-${groupKey}">
                ${group.permissions.map(p => {
                    const checked = role.permissions.includes(p) || role.permissions.includes('*') ? 'checked' : '';
                    return `
                        <div class="form-check">
                            <input class="form-check-input perm-checkbox edit-perm-group-${groupKey}" type="checkbox" value="${p}" id="edit-perm-${p}" ${checked}>
                            <label class="form-check-label" for="edit-perm-${p}">${p}</label>
                        </div>
                    `;
                }).join('')}
            </div>
        `;
    }
    
    const modal = `
        <div class="modal fade" id="edit-role-modal">
            <div class="modal-dialog modal-lg">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title">编辑角色 - ${role.name}</h5>
                        <button type="button" class="close" data-dismiss="modal">&times;</button>
                    </div>
                    <div class="modal-body">
                        <div class="row">
                            <div class="col-md-4">
                                <div class="form-group">
                                    <label>角色名称</label>
                                    <input type="text" class="form-control" id="edit-role-name" value="${role.name}">
                                </div>
                                <div class="form-group">
                                    <label>角色编码</label>
                                    <input type="text" class="form-control" value="${role.code}" readonly>
                                </div>
                                <div class="form-group">
                                    <label>描述</label>
                                    <textarea class="form-control" id="edit-role-desc" rows="2">${role.description || ''}</textarea>
                                </div>
                            </div>
                            <div class="col-md-8">
                                <label>权限配置</label>
                                <div class="border rounded p-3" style="max-height: 400px; overflow-y: auto;">
                                    ${permHtml}
                                </div>
                            </div>
                        </div>
                    </div>
                    <div class="modal-footer">
                        <button type="button" class="btn btn-secondary" data-dismiss="modal">取消</button>
                        <button type="button" class="btn btn-primary" onclick="saveEditRole('${id}')">保存</button>
                    </div>
                </div>
            </div>
        </div>
    `;
    
    $('body').append(modal);
    $('#edit-role-modal').modal('show');
    
    $('#edit-role-modal').on('hidden.bs.modal', function() {
        $(this).remove();
    });
}

function toggleEditGroupPermissions(groupKey) {
    const checked = $(`#edit-perm-group-${groupKey}`).is(':checked');
    $(`.edit-perm-group-${groupKey}`).prop('checked', checked);
}

async function saveEditRole(id) {
    const name = $('#edit-role-name').val();
    const description = $('#edit-role-desc').val();
    
    const permissions = [];
    $('.edit-perm-checkbox:checked').each(function() {
        permissions.push($(this).val());
    });
    
    const response = await api.put('/admin/roles/' + id, { name, description, permissions });
    
    if (response.code === 200) {
        alert('角色更新成功');
        $('#edit-role-modal').modal('hide');
        loadRolesData();
    } else {
        alert(response.msg || '更新失败');
    }
}

function deleteRole(id) {
    if (!confirm('确定删除该角色吗？')) return;
    
    api.delete('/admin/roles/' + id).then(res => {
        if (res.code === 200) {
            alert('删除成功');
            loadRolesData();
        } else {
            alert(res.msg || '删除失败');
        }
    });
}

async function initDefaultRoles() {
    if (!confirm('这将创建默认角色（经理、客服、技术员），是否继续？')) return;
    
    const response = await api.post('/admin/roles/init-defaults');
    
    if (response.code === 200) {
        alert('默认角色初始化成功');
        loadRolesData();
    } else {
        alert(response.msg || '初始化失败');
    }
}
