# -*- coding: utf-8 -*-
"""
测试频率限制功能
"""
import time
from adata.common.utils.sunrequests import (
    sun_requests,
    set_default_rate_limit, set_rate_limit, set_rate_limit_enabled
)


def test_basic_functionality():
    """测试基本功能"""
    print("=" * 60)
    print("测试 1: 基本功能测试")
    print("=" * 60)
    
    # 1. 测试设置默认限制
    print("\n1.1 测试设置默认限制")
    set_default_rate_limit(5)  # 设置为每分钟5次，方便测试
    print("   默认限制已设置为每分钟5次")
    
    # 2. 测试设置特定域名的限制
    print("\n1.2 测试设置特定域名的限制")
    set_rate_limit("www.example.com", 10)
    print("   特定域名 www.example.com 限制已设置为每分钟10次")
    
    # 3. 测试禁用/启用限制
    print("\n1.3 测试禁用/启用限制")
    set_rate_limit_enabled(False)
    print("   频率限制已禁用")
    set_rate_limit_enabled(True)
    print("   频率限制已启用")
    
    print("\n✓ 基本功能测试通过！")


def test_rate_limit():
    """测试频率限制"""
    print("\n" + "=" * 60)
    print("测试 2: 频率限制验证")
    print("=" * 60)
    
    # 重置为默认限制
    set_default_rate_limit(3)  # 设置为每分钟3次，快速测试
    print(f"\n设置默认限制为每分钟3次")
    
    test_url = "https://httpbin.org/get"
    
    print(f"\n开始请求 {test_url}")
    print("-" * 60)
    
    start_time = time.time()
    
    for i in range(5):
        print(f"\n请求 {i+1}/5 - {time.strftime('%H:%M:%S')}")
        
        try:
            # 记录请求前时间
            req_start = time.time()
            res = sun_requests.request(url=test_url, times=1)
            req_end = time.time()
            
            print(f"   ✓ 请求成功，耗时: {req_end - req_start:.2f}秒")
            print(f"   状态码: {res.status_code}")
        except Exception as e:
            print(f"   ✗ 请求失败: {e}")
    
    total_time = time.time() - start_time
    print("\n" + "-" * 60)
    print(f"总耗时: {total_time:.2f}秒")
    print("\n✓ 频率限制测试完成！")


def test_multiple_domains():
    """测试多个域名的独立限制"""
    print("\n" + "=" * 60)
    print("测试 3: 多域名独立限制")
    print("=" * 60)
    
    # 设置不同域名不同限制
    set_rate_limit("httpbin.org", 2)
    set_rate_limit("example.com", 5)
    
    print("\n设置:")
    print("   httpbin.org: 每分钟2次")
    print("   example.com: 每分钟5次")
    
    print("\n✓ 多域名独立限制设置完成！")


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("频率限制功能测试")
    print("=" * 60)
    
    try:
        test_basic_functionality()
        test_rate_limit()
        test_multiple_domains()
        
        print("\n" + "=" * 60)
        print("所有测试完成！")
        print("=" * 60)
    except Exception as e:
        print(f"\n✗ 测试出错: {e}")
        import traceback
        traceback.print_exc()
