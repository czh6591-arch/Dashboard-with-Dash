from dash import html, dcc
import dash_bootstrap_components as dbc

def create_login_layout():
    """创建登录页面布局"""
    return dbc.Container([
        dbc.Row([
            dbc.Col([
                html.Div([
                    html.H2("用户登录", className="text-center mb-4"),
                    dbc.Card([
                        dbc.CardBody([
                            html.Div(id="login-message", className="mb-3"),
                            dbc.Form([
                                html.Div([
                                    dbc.Label("用户名:"),
                                    dbc.Input(id="login-username", type="text", placeholder="请输入用户名"),
                                ], className="mb-3"),
                                html.Div([
                                    dbc.Label("密码:"),
                                    dbc.Input(id="login-password", type="password", placeholder="请输入密码"),
                                ], className="mb-3"),
                                dbc.Button("登录", id="login-button", color="primary", className="w-100 mb-2"),
                                html.Hr(),
                                html.P("还没有账户？", className="text-center mb-2"),
                                dbc.Button("注册新账户", id="go-to-register", color="secondary", outline=True, className="w-100"),
                            ])
                        ])
                    ], className="shadow-sm")
                ], className="mt-5", style={"max-width": "400px", "margin": "0 auto"})
            ], width=12)
        ])
    ], fluid=True)

def create_register_layout():
    """创建注册页面布局"""
    return dbc.Container([
        dbc.Row([
            dbc.Col([
                html.Div([
                    html.H2("用户注册", className="text-center mb-4"),
                    dbc.Card([
                        dbc.CardBody([
                            html.Div(id="register-message", className="mb-3"),
                            dbc.Form([
                                html.Div([
                                    dbc.Label("用户名:"),
                                    dbc.Input(id="register-username", type="text", placeholder="请输入用户名"),
                                ], className="mb-3"),
                                html.Div([
                                    dbc.Label("密码:"),
                                    dbc.Input(id="register-password", type="password", placeholder="请输入密码"),
                                ], className="mb-3"),
                                html.Div([
                                    dbc.Label("确认密码:"),
                                    dbc.Input(id="register-confirm-password", type="password", placeholder="请再次输入密码"),
                                ], className="mb-3"),
                                dbc.Button("注册", id="register-button", color="success", className="w-100 mb-2"),
                                html.Hr(),
                                html.P("已有账户？", className="text-center mb-2"),
                                dbc.Button("返回登录", id="go-to-login", color="secondary", outline=True, className="w-100"),
                            ])
                        ])
                    ], className="shadow-sm")
                ], className="mt-5", style={"max-width": "400px", "margin": "0 auto"})
            ], width=12)
        ])
    ], fluid=True)

def create_sidebar_filters(data):
    """创建多维度筛选器"""
    # 获取数据中的唯一值
    unique_makes = sorted(data['make'].unique()) if 'make' in data.columns else []
    unique_body_styles = sorted(data['body-style'].unique()) if 'body-style' in data.columns else []
    unique_drive_wheels = sorted(data['drive-wheels'].unique()) if 'drive-wheels' in data.columns else []
    unique_fuel_type = sorted(data['fuel-type'].unique()) if 'fuel-type' in data.columns else []
    unique_aspiration = sorted(data['aspiration'].unique()) if 'aspiration' in data.columns else []
    
    # 数值范围
    min_price = data['price'].min() if 'price' in data.columns else 0
    max_price = data['price'].max() if 'price' in data.columns else 100000
    min_horsepower = data['horsepower'].min() if 'horsepower' in data.columns else 50
    max_horsepower = data['horsepower'].max() if 'horsepower' in data.columns else 300
    min_mpg = data['highway-mpg'].min() if 'highway-mpg' in data.columns else 10
    max_mpg = data['highway-mpg'].max() if 'highway-mpg' in data.columns else 50
    
    return html.Div([
        html.H4("多维度筛选器", className="mb-4"),
        
        # 分类筛选 - 基本信息
        html.H5("分类筛选", className="mb-3"),
        html.Div([
            html.Label("制造商:"),
            dcc.Dropdown(
                id="filter-make",
                options=[{"label": make, "value": make} for make in unique_makes],
                value=[],
                multi=True,
                placeholder="选择制造商"
            ),
        ], className="mb-3"),
        
        html.Div([
            html.Label("车身类型:"),
            dcc.Dropdown(
                id="filter-body-style",
                options=[{"label": style, "value": style} for style in unique_body_styles],
                value=[],
                multi=True,
                placeholder="选择车身类型"
            ),
        ], className="mb-3"),
        
        html.Div([
            html.Label("驱动方式:"),
            dcc.Dropdown(
                id="filter-drive-wheels",
                options=[{"label": wheel, "value": wheel} for wheel in unique_drive_wheels],
                value=[],
                multi=True,
                placeholder="选择驱动方式"
            ),
        ], className="mb-3"),
        
        html.Div([
            html.Label("燃料类型:"),
            dcc.Dropdown(
                id="filter-fuel-type",
                options=[{"label": fuel, "value": fuel} for fuel in unique_fuel_type],
                value=[],
                multi=True,
                placeholder="选择燃料类型"
            ),
        ], className="mb-3"),
        
        html.Div([
            html.Label("进气方式:"),
            dcc.Dropdown(
                id="filter-aspiration",
                options=[{"label": asp, "value": asp} for asp in unique_aspiration],
                value=[],
                multi=True,
                placeholder="选择进气方式"
            ),
        ], className="mb-3"),
        
        html.Hr(),
        
        # 数值范围筛选
        html.H5("价格范围", className="mb-3"),
        html.Div([
            dcc.RangeSlider(
                id="filter-price-range",
                min=min_price,
                max=max_price,
                step=1000,
                value=[min_price, max_price],
                marks={
                    min_price: f"${min_price:,.0f}",
                    max_price: f"${max_price:,.0f}"
                },
                tooltip={"always_visible": True, "placement": "bottom"}
            ),
            html.Div([
                html.Span(f"${min_price:,.0f}", className="range-value"),
                html.Span(f"${max_price:,.0f}", className="range-value", style={"float": "right"})
            ], className="range-display mb-2")
        ], className="mb-3"),
        
        html.H5("马力范围", className="mb-3"),
        html.Div([
            dcc.RangeSlider(
                id="filter-horsepower-range",
                min=min_horsepower,
                max=max_horsepower,
                step=5,
                value=[min_horsepower, max_horsepower],
                marks={
                    min_horsepower: f"{min_horsepower}",
                    max_horsepower: f"{max_horsepower}"
                },
                tooltip={"always_visible": True, "placement": "bottom"}
            ),
            html.Div([
                html.Span(f"{min_horsepower}", className="range-value"),
                html.Span(f"{max_horsepower}", className="range-value", style={"float": "right"})
            ], className="range-display mb-2")
        ], className="mb-3"),
        
        html.H5("油耗范围", className="mb-3"),
        html.Div([
            dcc.RangeSlider(
                id="filter-mpg-range",
                min=min_mpg,
                max=max_mpg,
                step=1,
                value=[min_mpg, max_mpg],
                marks={
                    min_mpg: f"{min_mpg}",
                    max_mpg: f"{max_mpg}"
                },
                tooltip={"always_visible": True, "placement": "bottom"}
            ),
            html.Div([
                html.Span(f"{min_mpg}", className="range-value"),
                html.Span(f"{max_mpg}", className="range-value", style={"float": "right"})
            ], className="range-display mb-2")
        ], className="mb-3"),
        
        html.Hr(),
        
        # 操作按钮
        dbc.Button("重置筛选", id="reset-filters", color="outline-secondary", className="w-100 mb-2"),
        dbc.Button("退出登录", id="logout-button", color="outline-danger", className="w-100"),
        
    ], className="p-3", style={
        "background-color": "#f8f9fa",
        "border-radius": "8px",
        "box-shadow": "0 2px 4px rgba(0,0,0,0.1)"
    })

def create_main_layout_with_sidebar(original_content, data):
    """创建带侧边栏的主布局"""
    return html.Div([
        # 顶部导航栏
        dbc.Navbar([
            dbc.Container([
                dbc.NavbarBrand("汽车数据分析仪表板", href="#"),
                dbc.Nav([
                    dbc.NavItem(dbc.NavLink("首页", href="/", active=True)),
                    dbc.NavItem(dbc.NavLink("分析", href="/analysis")),
                    dbc.DropdownMenu(
                        children=[
                            dbc.DropdownMenuItem("个人资料", header=True),
                            dbc.DropdownMenuItem("设置", href="#"),
                            dbc.DropdownMenuItem(divider=True),
                            dbc.DropdownMenuItem("退出登录", id="logout-button", n_clicks=0),
                        ],
                        nav=True,
                        in_navbar=True,
                        label="用户",
                    ),
                ], className="ml-auto", navbar=True),
            ])
        ], color="dark", dark=True, className="mb-4"),
        
        dbc.Container([
            dbc.Row([
                # 侧边栏筛选器
                dbc.Col([
                    create_sidebar_filters(data)
                ], width=3),
                
                # 主内容区域
                dbc.Col([
                    html.Div(original_content)
                ], width=9),
            ])
        ], fluid=True),
        
        # 存储组件
        dcc.Store(id="session-store", storage_type="session"),
        dcc.Location(id="url", refresh=True),
    ])