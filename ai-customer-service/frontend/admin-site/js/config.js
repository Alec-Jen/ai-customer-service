// API配置
// 本地测试使用IP:13000，生产环境使用相对路径/api
window.API_CONFIG = {
    baseURL: (function() {
        const host = window.location.hostname;
        const port = window.location.port;
        // 本地开发或直接IP访问
        if (host === 'localhost' || host === '127.0.0.1' || port === '13000') {
            return 'http://' + host + ':13000/api';
        }
        // 生产环境使用相对路径
        return '/api';
    })(),
    
    // 超时设置
    timeout: 30000,
    
    // 请求拦截
    beforeSend: function(xhr) {
        const token = localStorage.getItem('admin_token');
        if (token) {
            xhr.setRequestHeader('Authorization', 'Bearer ' + token);
        }
    }
};

// API请求封装
window.api = {
    async request(method, url, data = null, params = null) {
        const options = {
            method: method,
            headers: {
                'Content-Type': 'application/json'
            }
        };
        
        const token = localStorage.getItem('admin_token');
        if (token) {
            options.headers['Authorization'] = 'Bearer ' + token;
        }
        
        let queryString = '';
        if (params) {
            queryString = '?' + Object.keys(params)
                .map(key => key + '=' + encodeURIComponent(params[key]))
                .join('&');
        }
        
        if (data && (method === 'POST' || method === 'PUT')) {
            options.body = JSON.stringify(data);
        }
        
        try {
            const response = await fetch(API_CONFIG.baseURL + url + queryString, options);
            const result = await response.json();
            return result;
        } catch (error) {
            console.error('API Error:', error);
            return { code: 500, msg: '网络请求失败', data: null };
        }
    },
    
    get(url, params) { return this.request('GET', url, null, params); },
    post(url, data) { return this.request('POST', url, data); },
    put(url, data) { return this.request('PUT', url, data); },
    delete(url) { return this.request('DELETE', url); }
};

// 工具函数
window.utils = {
    formatDate(date) {
        if (!date) return '-';
        const d = new Date(date);
        return d.toLocaleString('zh-CN');
    },
    
    formatMoney(amount) {
        if (!amount && amount !== 0) return '-';
        return '¥' + parseFloat(amount).toFixed(2);
    },
    
    truncate(str, length = 50) {
        if (!str) return '';
        return str.length > length ? str.substring(0, length) + '...' : str;
    },
    
    debounce(func, wait) {
        let timeout;
        return function(...args) {
            clearTimeout(timeout);
            timeout = setTimeout(() => func.apply(this, args), wait);
        };
    }
};

// 状态映射
window.STATUS_MAP = {
    lead_status: {
        'new': { label: '新建', class: 'badge-new' },
        'contacted': { label: '已联系', class: 'badge-contacted' },
        'qualified': { label: '已 qualified', class: 'badge-qualified' },
        'converted': { label: '已转化', class: 'badge-converted' },
        'lost': { label: '已流失', class: 'badge-lost' }
    },
    order_status: {
        'pending': { label: '待确认', class: 'badge-pending' },
        'confirmed': { label: '已确认', class: 'badge-processing' },
        'processing': { label: '处理中', class: 'badge-processing' },
        'completed': { label: '已完成', class: 'badge-resolved' },
        'cancelled': { label: '已取消', class: 'badge-closed' }
    },
    ticket_status: {
        'pending': { label: '待处理', class: 'badge-pending' },
        'processing': { label: '处理中', class: 'badge-processing' },
        'resolved': { label: '已解决', class: 'badge-resolved' },
        'closed': { label: '已关闭', class: 'badge-closed' }
    },
    ticket_priority: {
        'low': { label: '低', class: 'badge-low' },
        'medium': { label: '中', class: 'badge-medium' },
        'high': { label: '高', class: 'badge-high' },
        'urgent': { label: '紧急', class: 'badge-urgent' }
    },
    intent_type: {
        'product_inquiry': '产品咨询',
        'service_booking': '服务预约',
        'cooperation': '合作洽谈',
        'price_quote': '价格询价',
        'other': '其他'
    },
    ticket_type: {
        'price_approval': '价格审批',
        'transfer': '转人工',
        'external_quote': '外部询价',
        'custom': '其他'
    }
};

// 获取状态HTML
window.getStatusBadge = function(type, value) {
    const map = STATUS_MAP[type] || {};
    const status = map[value] || { label: value, class: 'badge-secondary' };
    return `<span class="badge badge-status ${status.class}">${status.label}</span>`;
};
