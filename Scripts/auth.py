import json
import hashlib
import os
from datetime import datetime, timedelta
import secrets

class UserManager:
    def __init__(self, users_file='users.json'):
        self.users_file = users_file
        self.users = self.load_users()
        self.sessions = {}  # 简单的会话存储
    
    def load_users(self):
        """加载用户数据"""
        try:
            if os.path.exists(self.users_file):
                with open(self.users_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            return []
        except Exception as e:
            print(f"Error loading users: {e}")
            return []
    
    def save_users(self):
        """保存用户数据"""
        try:
            with open(self.users_file, 'w', encoding='utf-8') as f:
                json.dump(self.users, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error saving users: {e}")
            return False
    
    def hash_password(self, password):
        """密码哈希"""
        return hashlib.sha256(password.encode('utf-8')).hexdigest()
    
    def register_user(self, username, password):
        """注册用户"""
        # 检查用户名是否已存在
        if any(user['username'] == username for user in self.users):
            return False, "用户名已存在"
        
        # 创建新用户
        new_user = {
            'username': username,
            'password': self.hash_password(password),
            'created_at': datetime.now().isoformat(),
            'last_login': None
        }
        
        self.users.append(new_user)
        if self.save_users():
            return True, "注册成功"
        else:
            self.users.pop()  # 回滚
            return False, "保存用户数据失败"
    
    def authenticate_user(self, username, password):
        """验证用户"""
        for user in self.users:
            if user['username'] == username and user['password'] == self.hash_password(password):
                # 更新最后登录时间
                user['last_login'] = datetime.now().isoformat()
                self.save_users()
                return True, user
        return False, None
    
    def create_session(self, username):
        """创建会话"""
        session_id = secrets.token_urlsafe(32)
        self.sessions[session_id] = {
            'username': username,
            'created_at': datetime.now().isoformat(),
            'expires_at': (datetime.now() + timedelta(hours=24)).isoformat()
        }
        return session_id
    
    def validate_session(self, session_id):
        """验证会话"""
        if session_id not in self.sessions:
            return False, None
        
        session = self.sessions[session_id]
        expires_at = datetime.fromisoformat(session['expires_at'])
        
        if datetime.now() > expires_at:
            del self.sessions[session_id]
            return False, None
        
        return True, session['username']
    
    def logout_user(self, session_id):
        """用户登出"""
        if session_id in self.sessions:
            del self.sessions[session_id]
            return True
        return False

# 创建全局用户管理器实例
user_manager = UserManager()