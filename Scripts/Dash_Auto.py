import pandas as pd
import dash
from dash import html, dcc, no_update
from dash.dependencies import Input, Output, State
import plotly.graph_objects as go
import plotly.express as px
import dash_bootstrap_components as dbc
from flask import session, redirect, request, jsonify
import json
from functools import wraps

# 导入自定义模块
from auth import user_manager
from components import create_login_layout, create_register_layout, create_main_layout_with_sidebar
from utils import apply_filters, validate_filters

app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])
app.config.suppress_callback_exceptions = True

# 设置Flask密钥用于会话管理
app.server.secret_key = 'your-secret-key-here-change-in-production'

# 读取汽车数据
auto_data = pd.read_csv('Datasets/automobileEDA.csv', encoding="ISO-8859-1")

def require_login(f):
    """登录保护装饰器"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # 检查会话
        session_id = session.get('session_id')
        if not session_id:
            # 如果没有会话ID，重定向到登录页
            return redirect('/')
        
        # 验证会话
        is_valid, username = user_manager.validate_session(session_id)
        if not is_valid:
            # 如果会话无效，清除会话并重定向
            session.pop('session_id', None)
            return redirect('/')
        
        # 会话有效，继续执行
        return f(*args, **kwargs)
    
    return decorated_function

# 定义页面布局函数
def serve_login_page():
    return create_login_layout()

def serve_register_page():
    return create_register_layout()

def serve_main_page():
    # 原有的图表内容
    original_content = [
        html.H1('Car Automobile Components', 
                style={'textAlign': 'center', 'color': '#503D36', 'font-size': 24}),
        
        html.Div([
            html.Div(
                html.H2('Drive Wheels Type:', style={'margin-right': '2em'}),
            ),
            dcc.Dropdown(
                id='demo-dropdown',
                options=[
                    {'label': 'Rear Wheel Drive', 'value': 'rwd'},
                    {'label': 'Front Wheel Drive', 'value': 'fwd'},
                    {'label': 'Four Wheel Drive', 'value': '4wd'}
                ],
                value='rwd'
            ),
            html.Div([
                html.Div([], id='plot1'),
                html.Div([], id='plot2')
            ], style={'display': 'flex'}),
        ])
    ]
    
    return create_main_layout_with_sidebar(original_content, auto_data)

# 设置初始布局为登录页
app.layout = html.Div([
    dcc.Location(id='url', refresh=False),
    html.Div(id='page-content')
])

# 页面路由回调
@app.callback(
    Output('page-content', 'children'),
    [Input('url', 'pathname')]
)
def display_page(pathname):
    if pathname == '/register':
        return serve_register_page()
    elif pathname == '/dashboard':
        # 检查是否已经登录
        session_id = session.get('session_id')
        if session_id and user_manager.validate_session(session_id)[0]:
            return serve_main_page()
        else:
            # 未登录，显示登录页
            return serve_login_page()
    else:
        return serve_login_page()

# 登录回调
@app.callback(
    [Output('login-message', 'children'),
     Output('url', 'pathname', allow_duplicate=True)],
    [Input('login-button', 'n_clicks')],
    [State('login-username', 'value'),
     State('login-password', 'value')],
    prevent_initial_call=True
)
def handle_login(n_clicks, username, password):
    if n_clicks is None:
        return "", no_update
    
    if not username or not password:
        return dbc.Alert("请输入用户名和密码", color="danger", dismissible=True), no_update
    
    success, user = user_manager.authenticate_user(username, password)
    
    if success:
        # 创建会话
        session_id = user_manager.create_session(username)
        session['session_id'] = session_id
        session['username'] = username
        
        # 返回成功消息和重定向到仪表板
        return dbc.Alert("登录成功！正在跳转...", color="success", dismissible=True), '/dashboard'
    else:
        return dbc.Alert("用户名或密码错误", color="danger", dismissible=True), no_update

# 注册回调
@app.callback(
    [Output('register-message', 'children'),
     Output('url', 'pathname', allow_duplicate=True)],
    [Input('register-button', 'n_clicks')],
    [State('register-username', 'value'),
     State('register-password', 'value'),
     State('register-confirm-password', 'value')],
    prevent_initial_call=True
)
def handle_register(n_clicks, username, password, confirm_password):
    if n_clicks is None:
        return "", no_update
    
    if not username or not password:
        return dbc.Alert("请填写所有字段", color="danger", dismissible=True), no_update
    
    if password != confirm_password:
        return dbc.Alert("两次输入的密码不一致", color="danger", dismissible=True), no_update
    
    if len(password) < 6:
        return dbc.Alert("密码长度至少为6位", color="danger", dismissible=True), no_update
    
    success, message = user_manager.register_user(username, password)
    
    if success:
        return dbc.Alert(f"注册成功！{message}", color="success", dismissible=True), '/'
    else:
        return dbc.Alert(f"注册失败：{message}", color="danger", dismissible=True), no_update

# 页面切换回调 - 移除这个回调，避免重复输出
# 登录和注册页面的切换通过登录/注册回调中的URL重定向处理

# 原有的图表回调函数，添加筛选逻辑
@app.callback(
    [Output('plot1', 'children'),
     Output('plot2', 'children')],
    [Input('demo-dropdown', 'value'),
     Input('filter-make', 'value'),
     Input('filter-body-style', 'value'),
     Input('filter-drive-wheels', 'value'),
     Input('filter-fuel-type', 'value'),
     Input('filter-aspiration', 'value'),
     Input('filter-price-range', 'value'),
     Input('filter-horsepower-range', 'value'),
     Input('filter-mpg-range', 'value')]
)
def display_selected_drive_charts(value, selected_makes, selected_body_styles, selected_drive_wheels, 
                                selected_fuel_types, selected_aspirations, price_range, horsepower_range, mpg_range):
    # 开始筛选数据
    filtered_df = auto_data.copy()
    
    # 应用筛选器
    filters = {
        'make': selected_makes or [],
        'body_style': selected_body_styles or [],
        'drive_wheels': selected_drive_wheels or [],
        'fuel_type': selected_fuel_types or [],
        'aspiration': selected_aspirations or [],
        'price_range': price_range,
        'horsepower_range': horsepower_range,
        'mpg_range': mpg_range
    }
    
    # 验证筛选器
    errors = validate_filters(filters, auto_data)
    if errors:
        # 如果有错误，显示错误信息
        error_message = html.Div([
            html.Div("筛选器错误:", style={'color': 'red', 'font-weight': 'bold'}),
            html.Ul([html.Li(error) for error in errors])
        ])
        return error_message, error_message
    
    # 应用筛选
    filtered_df = apply_filters(filtered_df, filters)
    
    # 原有的筛选逻辑
    filtered_df = filtered_df[filtered_df['drive-wheels'] == value].groupby(['drive-wheels', 'body-style'], as_index=False).mean()
    
    # 检查是否有数据
    if filtered_df.empty:
        no_data_message = html.Div([
            html.H4("无数据", style={'textAlign': 'center', 'color': '#666'}),
            html.P("当前筛选条件下没有数据，请调整筛选器。", style={'textAlign': 'center'})
        ])
        return no_data_message, no_data_message
    
    fig1 = px.pie(filtered_df, values='price', names='body-style', title="Pie Chart")
    fig2 = px.bar(filtered_df, x='body-style', y='price', title='Bar Chart')
    
    return [dcc.Graph(figure=fig1), dcc.Graph(figure=fig2)]

# 重置筛选器回调
@app.callback(
    [Output('filter-make', 'value'),
     Output('filter-body-style', 'value'),
     Output('filter-drive-wheels', 'value'),
     Output('filter-fuel-type', 'value'),
     Output('filter-aspiration', 'value'),
     Output('filter-price-range', 'value'),
     Output('filter-horsepower-range', 'value'),
     Output('filter-mpg-range', 'value')],
    [Input('reset-filters', 'n_clicks')]
)
def reset_filters(n_clicks):
    if n_clicks is None:
        return no_update, no_update, no_update, no_update, no_update, no_update, no_update, no_update
    
    # 重置所有筛选器到默认值
    min_price = auto_data['price'].min()
    max_price = auto_data['price'].max()
    min_horsepower = auto_data['horsepower'].min()
    max_horsepower = auto_data['horsepower'].max()
    min_mpg = auto_data['highway-mpg'].min()
    max_mpg = auto_data['highway-mpg'].max()
    
    return [], [], [], [], [], [min_price, max_price], [min_horsepower, max_horsepower], [min_mpg, max_mpg]

# 退出登录回调
@app.callback(
    Output('url', 'pathname', allow_duplicate=True),
    [Input('logout-button', 'n_clicks')],
    prevent_initial_call=True
)
def logout(n_clicks):
    if n_clicks:
        # 清除会话
        session_id = session.get('session_id')
        if session_id:
            user_manager.logout_user(session_id)
        session.clear()
        return '/'
    return no_update

# Flask路由用于会话验证
@app.server.route('/api/check_session')
def check_session():
    """检查会话是否有效"""
    session_id = session.get('session_id')
    if session_id:
        is_valid, username = user_manager.validate_session(session_id)
        if is_valid:
            return jsonify({'valid': True, 'username': username})
    
    return jsonify({'valid': False})

if __name__ == '__main__':
    app.run(debug=True, port=8050)