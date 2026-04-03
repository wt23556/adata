# -*- coding: utf-8 -*-
"""
代理:https://jahttp.zhimaruanjian.com/getapi/

@desc: adata 请求工具类
@author: 1nchaos
@time:2023/3/30
@log: 封装请求次数
"""

import threading
import time
from urllib.parse import urlparse
from collections import defaultdict, deque

import requests


class RateLimiter:
    """
    频率限制器，用于控制同一域名的请求频率
    """
    _default_limit = 30
    _limits = {}
    _requests = defaultdict(deque)
    _lock = threading.Lock()

    @classmethod
    def set_limit(cls, domain, limit):
        """
        设置指定域名的请求频率限制
        :param domain: 域名
        :param limit: 每分钟允许的请求次数
        """
        with cls._lock:
            cls._limits[domain] = limit

    @classmethod
    def set_default_limit(cls, limit):
        """
        设置默认的请求频率限制
        :param limit: 每分钟允许的请求次数
        """
        with cls._lock:
            cls._default_limit = limit

    @classmethod
    def _get_limit(cls, domain):
        """获取域名的限制次数"""
        return cls._limits.get(domain, cls._default_limit)

    @classmethod
    def _clean_old_requests(cls, domain, now):
        """清理一分钟前的请求记录"""
        requests = cls._requests[domain]
        while requests and now - requests[0] > 60:
            requests.popleft()

    @classmethod
    def acquire(cls, url):
        """
        尝试获取请求许可，如果超过限制则等待
        :param url: 请求的URL
        """
        parsed = urlparse(url)
        domain = parsed.netloc

        with cls._lock:
            now = time.time()
            cls._clean_old_requests(domain, now)
            limit = cls._get_limit(domain)

            if len(cls._requests[domain]) >= limit:
                wait_time = 60 - (now - cls._requests[domain][0])
                if wait_time > 0:
                    time.sleep(wait_time)
                now = time.time()
                cls._clean_old_requests(domain, now)

            cls._requests[domain].append(now)


class SunProxy(object):
    _data = {}
    _instance_lock = threading.Lock()
    _instance = None

    def __init__(self):
        pass

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            with cls._instance_lock:
                if cls._instance is None:
                    cls._instance = object.__new__(cls)
        return cls._instance

    @classmethod
    def set(cls, key, value):
        cls._data[key] = value

    @classmethod
    def get(cls, key):
        return cls._data.get(key)

    @classmethod
    def delete(cls, key):
        if key in cls._data:
            del cls._data[key]


class SunRequests(object):
    def __init__(self, sun_proxy: SunProxy = None) -> None:
        super().__init__()
        self.sun_proxy = sun_proxy
        self._rate_limit_enabled = True

    def set_rate_limit_enabled(self, enabled):
        """
        设置是否启用频率限制
        :param enabled: True/False
        """
        self._rate_limit_enabled = enabled

    def request(self, method='get', url=None, times=3, retry_wait_time=1588, proxies=None, wait_time=None, **kwargs):
        """
        简单封装的请求，参考requests，增加循环次数和次数之间的等待时间
        :param proxies: 代理配置
        :param method: 请求方法： get；post
        :param url: url
        :param times: 次数，int
        :param retry_wait_time: 重试等待时间，毫秒
        :param wait_time: 等待时间：毫秒；表示每个请求的间隔时间，在请求之前等待sleep，主要用于防止请求太频繁的限制。
        :param kwargs: 其它 requests 参数，用法相同
        :return: res
        """
        # 0. 频率限制
        if self._rate_limit_enabled and url:
            RateLimiter.acquire(url)
        # 1. 获取设置代理
        proxies = self.__get_proxies(proxies)
        # 2. 请求数据结果
        res = None
        for i in range(times):
            if wait_time:
                time.sleep(wait_time / 1000)
            res = requests.request(method=method, url=url, proxies=proxies, **kwargs)
            if res.status_code in (200, 404):
                return res
            time.sleep(retry_wait_time / 1000)
            if i == times - 1:
                return res
        return res

    def __get_proxies(self, proxies):
        """
        获取代理配置
        """
        if proxies is None:
            proxies = {}
        is_proxy = SunProxy.get('is_proxy')
        ip = SunProxy.get('ip')
        proxy_url = SunProxy.get('proxy_url')
        if not ip and is_proxy and proxy_url:
            ip = requests.get(url=proxy_url).text.replace('\r\n', '') \
                .replace('\r', '').replace('\n', '').replace('\t', '')
        if is_proxy and ip:
            proxies = {'https': f"http://{ip}", 'http': f"http://{ip}"}
        return proxies


sun_requests = SunRequests()


def set_rate_limit(domain, limit):
    """
    设置指定域名的请求频率限制
    :param domain: 域名，例如 "www.baidu.com"
    :param limit: 每分钟允许的请求次数
    """
    RateLimiter.set_limit(domain, limit)


def set_default_rate_limit(limit):
    """
    设置默认的请求频率限制
    :param limit: 每分钟允许的请求次数
    """
    RateLimiter.set_default_limit(limit)


def set_rate_limit_enabled(enabled):
    """
    设置是否启用频率限制
    :param enabled: True/False
    """
    sun_requests.set_rate_limit_enabled(enabled)
