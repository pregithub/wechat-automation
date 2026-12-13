"""
企业微信 API 自动化机器人
功能：
1. 自动回复粉丝消息
2. 自动通过好友并拉群
3. 定时发送群发消息
"""

import os
import sys
import json
import time
import logging
import yaml
import requests
from datetime import datetime
from logging.handlers import RotatingFileHandler
from apscheduler.schedulers.blocking import BlockingScheduler

# ============== 配置 ==============
CONFIG_PATH = os.path.join(os.path.dirname(__file__), '..', 'config', 'config.yaml')

class WeChatWorkBot:
    """企业微信自动化机器人"""
    
    def __init__(self, config_path=CONFIG_PATH):
        self.load_config(config_path)
        self.access_token = None
        self.token_expires_at = 0
        self.setup_logging()
        
    def load_config(self, config_path):
        """加载配置文件"""
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)
            
    def setup_logging(self):
        """设置日志"""
        log_dir = os.path.join(os.path.dirname(__file__), '..', 'logs')
        os.makedirs(log_dir, exist_ok=True)
        
        log_file = os.path.join(log_dir, 'wechat_bot.log')
        
        self.logger = logging.getLogger('WeChatWorkBot')
        self.logger.setLevel(logging.INFO)
        
        # 文件日志
        handler = RotatingFileHandler(
            log_file, 
            maxBytes=self.config['logging']['max_bytes'],
            backupCount=self.config['logging']['backup_count']
        )
        handler.setFormatter(logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        ))
        self.logger.addHandler(handler)
        
        # 控制台日志
        console = logging.StreamHandler()
        console.setFormatter(logging.Formatter('%(levelname)s: %(message)s'))
        self.logger.addHandler(console)
        
    def get_access_token(self):
        """获取 access_token"""
        # 检查 token 是否有效
        if self.access_token and time.time() < self.token_expires_at:
            return self.access_token
            
        # 获取新 token
        url = f"https://qyapi.weixin.qq.com/cgi-bin/gettoken"
        params = {
            'corpid': self.config['corp_id'],
            'corpsecret': self.config['corp_secret']
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            if data.get('errcode') == 0:
                self.access_token = data['access_token']
                self.token_expires_at = time.time() + data['expires_in'] - 300
                self.logger.info("✅ Access token 获取成功")
                return self.access_token
            else:
                self.logger.error(f"❌ 获取 access token 失败: {data}")
                return None
        except Exception as e:
            self.logger.error(f"❌ 请求失败: {e}")
            return None
            
    def send_message(self, user_id, content, msg_type='text'):
        """发送消息"""
        if not self.access_token:
            self.get_access_token()
            
        url = f"https://qyapi.weixin.qq.com/cgi-bin/message/send"
        params = {'access_token': self.access_token}
        
        data = {
            'touser': user_id,
            'msgtype': msg_type,
            'agentid': self.config['agent_id']
        }
        
        if msg_type == 'text':
            data['text'] = {'content': content}
            
        try:
            response = requests.post(url, params=params, json=data, timeout=10)
            result = response.json()
            
            if result.get('errcode') == 0:
                self.logger.info(f"✅ 消息发送成功 to {user_id}")
                return True
            else:
                self.logger.error(f"❌ 消息发送失败: {result}")
                return False
        except Exception as e:
            self.logger.error(f"❌ 发送消息异常: {e}")
            return False
            
    def handle_auto_reply(self, user_id, message):
        """处理自动回复"""
        if not self.config['features']['auto_reply']:
            return
            
        keywords = self.config['auto_reply'].get('keywords', [])
        
        # 关键词匹配
        for kw in keywords:
            if kw['keyword'] in message:
                self.send_message(user_id, kw['reply'])
                self.logger.info(f"📝 关键词回复: {kw['keyword']}")
                return
                
        # 默认回复
        default = self.config['auto_reply'].get('default_reply')
        if default:
            self.send_message(user_id, default)
            
    def handle_new_friend(self, user_id):
        """处理新好友"""
        if not self.config['features']['auto_add_friend']:
            return
            
        cfg = self.config['auto_add_friend']
        
        # 发送欢迎消息
        if cfg.get('welcome_message'):
            self.send_message(user_id, cfg['welcome_message'])
            self.logger.info(f"👋 欢迎消息已发送 to {user_id}")
            
        # 自动拉群
        if cfg.get('auto_pull_to_group'):
            self.add_to_group(user_id, cfg.get('group_name', ''))
            
    def add_to_group(self, user_id, group_name):
        """添加用户到群聊"""
        # TODO: 实现企业微信群聊功能
        self.logger.info(f"👥 尝试将 {user_id} 拉入群: {group_name}")
        
    def send_scheduled_message(self, content=None):
        """发送定时消息"""
        if not self.config['features']['scheduled_message']:
            return
            
        cfg = self.config['scheduled_message']
        template = cfg.get('message_template', '')
        
        if content:
            message = template.format(content=content)
        else:
            message = template.format(content="今日暂无更新，请持续关注我们！")
            
        # TODO: 获取用户列表并发送
        self.logger.info(f"📢 定时消息: {message[:50]}...")
        
    def start_server(self):
        """启动消息服务器（模拟）"""
        self.logger.info("🚀 企业微信机器人启动中...")
        self.logger.info(f"📋 配置信息:")
        self.logger.info(f"   - 企业ID: {self.config.get('corp_id', '未配置')}")
        self.logger.info(f"   - 应用ID: {self.config.get('agent_id', '未配置')}")
        self.logger.info(f"   - 企业名称: {self.config.get('enterprise_name', '未配置')}")
        self.logger.info(f"   - 自动回复: {self.config['features']['auto_reply']}")
        self.logger.info(f"   - 自动通过好友: {self.config['features']['auto_add_friend']}")
        self.logger.info(f"   - 定时消息: {self.config['features']['scheduled_message']}")
        
        # 启动定时任务
        if self.config['features']['scheduled_message']:
            scheduler = BlockingScheduler()
            send_time = self.config['scheduled_message'].get('send_time', '08:00')
            hour, minute = map(int, send_time.split(':'))
            
            scheduler.add_job(
                self.send_scheduled_message,
                'cron',
                hour=hour,
                minute=minute,
                id='scheduled_message'
            )
            scheduler.start()
            self.logger.info(f"⏰ 定时任务已启动，每天 {send_time} 执行")

    def test_connection(self):
        """测试企业微信连接"""
        self.logger.info("🔍 测试企业微信连接...")
        
        if not self.config.get('corp_id'):
            self.logger.error("❌ corp_id 未配置")
            return False
            
        if not self.config.get('corp_secret'):
            self.logger.error("❌ corp_secret 未配置")
            return False
            
        if not self.config.get('agent_id'):
            self.logger.error("❌ agent_id 未配置")
            return False
            
        # 测试获取 token
        token = self.get_access_token()
        if token:
            self.logger.info("✅ 企业微信连接测试成功！")
            return True
        else:
            self.logger.error("❌ 企业微信连接测试失败")
            return False


# ============== 启动入口 ==============
if __name__ == '__main__':
    bot = WeChatWorkBot()
    
    # 测试连接
    if bot.test_connection():
        # 启动服务
        bot.start_server()
    else:
        print("\n" + "="*50)
        print("请先配置企业微信 API 凭证！")
        print("="*50)
        sys.exit(1)
