#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配置管理模块

负责加载和管理应用配置，支持从环境变量和.env文件读取配置
"""

import os
from dotenv import load_dotenv

# 加载.env文件
load_dotenv()

# 应用配置
APP_NAME = os.getenv('APP_NAME', 'ReadingMentor')
APP_VERSION = os.getenv('APP_VERSION', '1.0.0')
APP_ENV = os.getenv('APP_ENV', 'development')

# 服务器配置
SERVER_PORT = int(os.getenv('SERVER_PORT', '8501'))
SERVER_ADDRESS = os.getenv('SERVER_ADDRESS', 'localhost')

# OCR配置
OCR_ENABLED = os.getenv('OCR_ENABLED', 'true').lower() == 'true'
OCR_ENGINE = os.getenv('OCR_ENGINE', 'paddleocr')

# AI分析配置
AI_ANALYSIS_ENABLED = os.getenv('AI_ANALYSIS_ENABLED', 'true').lower() == 'true'
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')

# 数据库配置
DATABASE_PATH = os.getenv('DATABASE_PATH', './reading_errors.json')
KNOWLEDGE_BASE_PATH = os.getenv('KNOWLEDGE_BASE_PATH', './knowledge_base_complete.json')

# 日志配置
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')

# 功能开关
FEATURE_OCR = os.getenv('FEATURE_OCR', 'true').lower() == 'true'
FEATURE_AI_ANALYSIS = os.getenv('FEATURE_AI_ANALYSIS', 'true').lower() == 'true'
FEATURE_ABILITY_MAP = os.getenv('FEATURE_ABILITY_MAP', 'true').lower() == 'true'
FEATURE_KNOWLEDGE_BASE = os.getenv('FEATURE_KNOWLEDGE_BASE', 'true').lower() == 'true'

# 检查配置
def validate_config():
    """验证配置的有效性"""
    required_configs = []
    
    if FEATURE_AI_ANALYSIS and not OPENAI_API_KEY:
        print("警告: AI分析功能已启用，但未设置OPENAI_API_KEY")
    
    return True

# 打印配置信息
def print_config():
    """打印当前配置信息"""
    print(f"{APP_NAME} v{APP_VERSION}")
    print(f"环境: {APP_ENV}")
    print(f"服务器: {SERVER_ADDRESS}:{SERVER_PORT}")
    print(f"OCR功能: {'启用' if FEATURE_OCR else '禁用'} ({OCR_ENGINE})")
    print(f"AI分析: {'启用' if FEATURE_AI_ANALYSIS else '禁用'}")
    print(f"能力图谱: {'启用' if FEATURE_ABILITY_MAP else '禁用'}")
    print(f"知识库: {'启用' if FEATURE_KNOWLEDGE_BASE else '禁用'}")

# 验证配置
validate_config()