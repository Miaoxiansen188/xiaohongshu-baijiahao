#!/usr/bin/env python3
"""
热点抓取模块 - 抓取各平台热榜，筛选职场/打工人相关话题
"""

import requests
import json
import re
from datetime import datetime
from typing import List, Dict


class HotSpotFetcher:
    """热点抓取器"""

    # 职场相关关键词（用于筛选）
    WORK_KEYWORDS = [
        "工作", "职场", "工资", "薪资", "加班", "裁员", "辞职", "离职",
        "面试", "简历", "招聘", "求职", "offer", "996", "打工人",
        "老板", "同事", "摸鱼", "副业", "创业", "失业", "就业",
        "应届生", "毕业生", "跳槽", "涨薪", "社保", "公积金",
        "劳动法", "仲裁", "钉钉", "微信", "汇报", "PPT", "Excel",
        "内卷", "躺平", "35岁", "中年", "职业", "行业", "公司",
        "企业", "大厂", "互联网", "AI", "人工智能", "远程办公",
        " freelanc", "自由职业", "考公", "考研", "考编",
    ]

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"
        })

    def fetch_weibo_hot(self) -> List[Dict]:
        """抓取微博热搜"""
        try:
            url = "https://weibo.com/ajax/side/hotSearch"
            resp = self.session.get(url, timeout=10, headers={"Referer": "https://weibo.com/"})
            data = resp.json()
            items = []
            for item in data.get("data", {}).get("realtime", [])[:50]:
                word = item.get("word", "")
                if word:
                    items.append({
                        "platform": "微博",
                        "title": word,
                        "hot": item.get("raw_hot", 0),
                        "category": item.get("category", ""),
                        "url": f"https://s.weibo.com/weibo?q={word}",
                    })
            return items
        except Exception as e:
            print(f"[微博抓取失败] {e}")
            return []

    def fetch_zhihu_hot(self) -> List[Dict]:
        """抓取知乎热榜"""
        try:
            url = "https://api.zhihu.com/topstory/hot-lists/total"
            resp = self.session.get(url, timeout=10, headers={"Referer": "https://www.zhihu.com/hot"})
            data = resp.json()
            items = []
            for item in data.get("data", [])[:50]:
                target = item.get("target", {})
                title = target.get("title", "")
                if title:
                    items.append({
                        "platform": "知乎",
                        "title": title,
                        "hot": item.get("detail_text", ""),
                        "category": "",
                        "url": target.get("url", ""),
                    })
            return items
        except Exception as e:
            print(f"[知乎抓取失败] {e}")
            return []

    def fetch_baidu_hot(self) -> List[Dict]:
        """抓取百度热搜"""
        try:
            url = "https://top.baidu.com/api/board?tab=realtime"
            resp = self.session.get(url, timeout=10)
            data = resp.json()
            items = []
            for item in data.get("data", {}).get("cards", [{}])[0].get("content", [])[:50]:
                word = item.get("word", "")
                if word:
                    items.append({
                        "platform": "百度",
                        "title": word,
                        "hot": item.get("hotScore", 0),
                        "category": item.get("category", ""),
                        "url": item.get("rawUrl", ""),
                    })
            return items
        except Exception as e:
            print(f"[百度抓取失败] {e}")
            return []

    def fetch_bilibili_hot(self) -> List[Dict]:
        """抓取B站热榜"""
        try:
            url = "https://api.bilibili.com/x/web-interface/ranking/v2?rid=0&type=all"
            resp = self.session.get(url, timeout=10)
            data = resp.json()
            items = []
            for item in data.get("data", {}).get("list", [])[:50]:
                title = item.get("title", "")
                if title:
                    items.append({
                        "platform": "B站",
                        "title": title,
                        "hot": item.get("stat", {}).get("view", 0),
                        "category": item.get("tname", ""),
                        "url": f"https://www.bilibili.com/video/{item.get('bvid', '')}",
                    })
            return items
        except Exception as e:
            print(f"[B站抓取失败] {e}")
            return []

    def is_work_related(self, title: str) -> bool:
        """判断是否为职场相关话题"""
        title_lower = title.lower()
        return any(kw in title_lower for kw in self.WORK_KEYWORDS)

    def score_topic(self, title: str) -> int:
        """给话题打分，越高越适合职场内容"""
        score = 0
        title_lower = title.lower()

        # 高优先级关键词
        high_priority = ["裁员", "失业", "加班", "工资", "薪资", "996", "辞职",
                         "面试", "求职", "招聘", "应届生", "毕业生", "跳槽", "涨薪"]
        for kw in high_priority:
            if kw in title_lower:
                score += 10

        # 中优先级关键词
        mid_priority = ["工作", "职场", "打工人", "老板", "同事", "内卷", "躺平",
                        "35岁", "大厂", "互联网", "副业", "创业"]
        for kw in mid_priority:
            if kw in title_lower:
                score += 5

        # 低优先级关键词
        low_priority = ["AI", "人工智能", "PPT", "Excel", "汇报", "企业", "公司"]
        for kw in low_priority:
            if kw in title_lower:
                score += 2

        return score

    def fetch_all(self) -> Dict:
        """抓取所有平台热榜并筛选"""
        print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 开始抓取热点...")

        all_items = []
        all_items.extend(self.fetch_weibo_hot())
        all_items.extend(self.fetch_zhihu_hot())
        all_items.extend(self.fetch_baidu_hot())
        all_items.extend(self.fetch_bilibili_hot())

        print(f"共抓取到 {len(all_items)} 条热点")

        # 筛选职场相关
        work_items = [item for item in all_items if self.is_work_related(item["title"])]
        print(f"其中职场相关 {len(work_items)} 条")

        # 去重（按标题）
        seen = set()
        unique_items = []
        for item in work_items:
            if item["title"] not in seen:
                seen.add(item["title"])
                item["score"] = self.score_topic(item["title"])
                unique_items.append(item)

        # 按分数排序
        unique_items.sort(key=lambda x: x["score"], reverse=True)

        # 选取 top 10（只保留得分 > 0 的）
        top_items = [item for item in unique_items if item["score"] > 0][:10]

        result = {
            "fetch_time": datetime.now().isoformat(),
            "total_fetched": len(all_items),
            "work_related": len(unique_items),
            "top_topics": top_items,
            "all_raw": all_items[:30],  # 保留前30条原始数据备用
        }

        print(f"最终筛选出 {len(top_items)} 条高价值职场话题")
        for i, item in enumerate(top_items, 1):
            print(f"  {i}. [{item['platform']}] {item['title']} (score:{item['score']})")

        return result

    def save(self, data: Dict, filepath: str):
        """保存到文件"""
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"热点数据已保存: {filepath}")


if __name__ == "__main__":
    import os
    fetcher = HotSpotFetcher()
    data = fetcher.fetch_all()
    output_dir = os.path.join(os.path.dirname(__file__), "..", "output")
    os.makedirs(output_dir, exist_ok=True)
    fetcher.save(data, os.path.join(output_dir, f"hotspots_{datetime.now().strftime('%Y%m%d')}.json"))
