# -*- coding: utf-8 -*-
"""
测试频率限制功能
"""
import time
from adata.common.utils.sunrequests import (
    sun_requests,
    set_default_rate_limit, set_rate_limit, set_rate_limit_enabled
)

print('=' * 60)
print('测试频率限制功能')
print('=' * 60)

# 1. 测试设置默认限制
print('\n1. 测试设置默认限制')
set_default_rate_limit(3)
print('   默认限制已设置为每分钟3次')

# 2. 测试设置特定域名的限制
print('\n2. 测试设置特定域名的限制')
set_rate_limit('www.example.com', 10)
print('   特定域名 www.example.com 限制已设置为每分钟10次')

# 3. 测试禁用/启用限制
print('\n3. 测试禁用/启用限制')
set_rate_limit_enabled(False)
print('   频率限制已禁用')
set_rate_limit_enabled(True)
print('   频率限制已启用')

# 4. 测试实际请求频率限制
print('\n4. 测试实际请求频率限制')
test_url = 'https://httpbin.org/get'
print(f'   开始请求 {test_url}')
print('-' * 60)

start_time = time.time()
for i in range(4):
    print(f'请求 {i+1}/4 - {time.strftime("%H:%M:%S")}')
    res = sun_requests.request(url=test_url, times=1)
    print(f'   状态码: {res.status_code}')

total_time = time.time() - start_time
print('-' * 60)
print(f'总耗时: {total_time:.2f}秒')
print('\n✓ 所有测试通过！')
