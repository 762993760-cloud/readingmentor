#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查知识库文件结构
"""

import json

# 读取知识库文件
try:
    with open('knowledge_base_complete.json', 'r', encoding='utf-8') as f:
        knowledge_base = json.load(f)
    
    print('知识库文件结构:')
    print('Keys:', list(knowledge_base.keys()))
    
    if 'curriculum_standard' in knowledge_base:
        print('\n课程标准已存在:')
        print('类型:', knowledge_base['curriculum_standard'].get('type', '未知'))
        print('标题:', knowledge_base['curriculum_standard'].get('title', '未知'))
    else:
        print('\n课程标准不存在')
        
    # 检查其他内容
    if '高考真题库' in knowledge_base:
        print(f'\n高考真题库条目数: {len(knowledge_base["高考真题库"])}')
    
    if '词汇库' in knowledge_base:
        print(f'词汇库条目数: {len(knowledge_base["词汇库"])}')
        
except Exception as e:
    print(f'读取文件失败: {e}')
    import traceback
    traceback.print_exc()